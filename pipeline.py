import os
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import matplotlib.pyplot as plt
import soundfile as sf
import librosa
import librosa.display
from simulator import simulate_packet_loss
from model import UNet1D

# Set random seed for reproducibility
np.random.seed(42)
torch.manual_seed(42)

class AudioWindowDataset(Dataset):
    def __init__(self, pristine_audio, corrupted_audio, window_size=2048, hop_size=512):
        self.pristine_audio = pristine_audio
        self.corrupted_audio = corrupted_audio
        self.window_size = window_size
        self.hop_size = hop_size
        
        # Calculate number of windows
        self.num_windows = (len(pristine_audio) - window_size) // hop_size + 1

    def __len__(self):
        return self.num_windows

    def __getitem__(self, idx):
        start = idx * self.hop_size
        end = start + self.window_size
        
        pristine_chunk = self.pristine_audio[start:end]
        corrupted_chunk = self.corrupted_audio[start:end]
        
        # Add channel dimension: (1, window_size)
        x = torch.tensor(corrupted_chunk, dtype=torch.float32).unsqueeze(0)
        y = torch.tensor(pristine_chunk, dtype=torch.float32).unsqueeze(0)
        
        return x, y

def generate_synthetic_audio(duration=10, sr=22050):
    """Generates a rich synthetic audio signal containing chords and sweeps."""
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # A chord (C major: C4, E4, G4) + a frequency sweep
    c4 = np.sin(2 * np.pi * 261.63 * t)
    e4 = np.sin(2 * np.pi * 329.63 * t)
    g4 = np.sin(2 * np.pi * 392.00 * t)
    
    # Sweep from 100Hz to 1000Hz
    sweep = np.sin(2 * np.pi * (100 + 900 * t / duration) * t)
    
    # Combine and normalize
    audio = c4 + 0.8 * e4 + 0.6 * g4 + 0.5 * sweep
    audio /= np.max(np.abs(audio))
    return audio, sr

def reconstruct_audio_overlap_add(model, corrupted_audio, mask, window_size=2048, hop_size=512, device="cpu"):
    """Reconstructs the full audio using overlap-add for smooth transitions, then replaces only masked regions."""
    model.eval()
    n_samples = len(corrupted_audio)
    reconstructed_full = np.zeros(n_samples, dtype=np.float32)
    window_weights = np.zeros(n_samples, dtype=np.float32)
    
    # Hann window for smooth overlap-add
    hann_win = np.hanning(window_size)
    
    num_windows = (n_samples - window_size) // hop_size + 1
    
    with torch.no_grad():
        for i in range(num_windows):
            start = i * hop_size
            end = start + window_size
            
            chunk = corrupted_audio[start:end]
            x = torch.tensor(chunk, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(device)
            pred = model(x).squeeze(0).squeeze(0).cpu().numpy()
            
            reconstructed_full[start:end] += pred * hann_win
            window_weights[start:end] += hann_win
            
    # Avoid division by zero
    window_weights[window_weights == 0] = 1e-8
    reconstructed_full /= window_weights
    
    # Seamless replacement: Only use AI predictions where the mask is 0 (packet lost)
    # For the rest, preserve the pristine/corrupted audio.
    final_output = corrupted_audio.copy()
    lost_indices = (mask == 0.0)
    final_output[lost_indices] = reconstructed_full[lost_indices]
    
    return final_output

def calculate_snr(pristine, reconstructed, mask):
    """Calculate Signal-to-Noise Ratio (SNR) in dB for the dropped regions."""
    lost_indices = (mask == 0.0)
    if not np.any(lost_indices): return float('inf')
    
    signal = pristine[lost_indices]
    noise = pristine[lost_indices] - reconstructed[lost_indices]
    
    signal_power = np.sum(signal ** 2)
    noise_power = np.sum(noise ** 2)
    
    if noise_power == 0: return float('inf')
    return 10 * np.log10(signal_power / noise_power)

def calculate_rmse(pristine, reconstructed, mask):
    """Calculate Root Mean Square Error (RMSE) for the dropped regions."""
    lost_indices = (mask == 0.0)
    if not np.any(lost_indices): return 0.0
    
    error = pristine[lost_indices] - reconstructed[lost_indices]
    return np.sqrt(np.mean(error ** 2))

def plot_and_save_comparison(original, corrupted, reconstructed, mask, sr, filename="waveform_comparison.png"):
    """Generates a 3x2 grid plot with waveforms and spectrograms."""
    plt.style.use('dark_background')
    fig, axes = plt.subplots(3, 2, figsize=(20, 12))
    
    time = np.arange(len(original)) / sr
    
    def plot_spec(ax, audio_data, title, color_theme):
        D = librosa.stft(audio_data)
        S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
        img = librosa.display.specshow(S_db, sr=sr, x_axis='time', y_axis='log', ax=ax, cmap='magma')
        ax.set_title(title, fontsize=14, color=color_theme, weight='bold')
    
    # 1. Original Waveform & Spectrogram
    axes[0, 0].plot(time, original, color='#00d2ff', alpha=0.8, linewidth=1)
    axes[0, 0].set_title("Original Waveform (Pristine)", fontsize=14, color='#00d2ff', weight='bold')
    plot_spec(axes[0, 1], original, "Original Spectrogram", '#00d2ff')
    
    # 2. Corrupted Waveform & Spectrogram
    axes[1, 0].plot(time, corrupted, color='#ff3f3f', alpha=0.8, linewidth=1)
    axes[1, 0].set_title("Corrupted Waveform (Visible Packet Drops)", fontsize=14, color='#ff3f3f', weight='bold')
    plot_spec(axes[1, 1], corrupted, "Corrupted Spectrogram", '#ff3f3f')
    
    # 3. AI-Reconstructed Waveform & Spectrogram
    axes[2, 0].plot(time, reconstructed, color='#00ff87', alpha=0.8, linewidth=1)
    
    # Find contiguous segments of mask == 0 to highlight in red
    diff = np.diff(np.concatenate(([1], mask, [1])))
    starts = np.where(diff == -1)[0]
    ends = np.where(diff == 1)[0]
    for start, end in zip(starts, ends):
        axes[2, 0].plot(time[start:end], reconstructed[start:end], color='#ff0055', linewidth=1.2)
        
    axes[2, 0].set_title("AI-Reconstructed Waveform (Gaps Filled)", fontsize=14, color='#00ff87', weight='bold')
    plot_spec(axes[2, 1], reconstructed, "Reconstructed Spectrogram", '#00ff87')
    
    # Formatting
    for ax in axes[:, 0]:
        ax.set_ylabel("Amplitude")
        ax.grid(True, linestyle='--', alpha=0.3)
        # Share x-axis for waveforms
        ax.set_xlim(0, time[-1])
        
    axes[2, 0].set_xlabel("Time (Seconds)")
    axes[2, 1].set_xlabel("Time (Seconds)")
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    print(f"Saved comparison visualization to {filename}")

def main():
    # 1. Load or Generate Audio
    input_file = "input.wav"
    if os.path.exists(input_file):
        print(f"Loading input audio file: {input_file}")
        audio, sr = librosa.load(input_file, sr=22050, mono=True)
    else:
        print("No input.wav found. Generating a rich synthetic audio signal...")
        audio, sr = generate_synthetic_audio(duration=8, sr=22050)
        sf.write(input_file, audio, sr)
        print(f"Saved synthetic audio to {input_file}")
        
    # 2. Simulate Packet Loss
    print("Simulating Bluetooth packet loss...")
    corrupted, mask = simulate_packet_loss(audio, sr, loss_rate=0.12, min_gap_ms=25, max_gap_ms=45)
    sf.write("corrupted.wav", corrupted, sr)
    
    # 3. Setup Dataset & Dataloader
    window_size = 2048
    hop_size = 512
    dataset = AudioWindowDataset(audio, corrupted, window_size=window_size, hop_size=hop_size)
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True)
    
    # 4. Initialize Model, Loss, Optimizer
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    model = UNet1D(window_size=window_size).to(device)
    model_path = "sonicbridge_unet.pth"
    
    # 5. Train or Load Model
    if os.path.exists(model_path):
        print(f"Loading pre-trained 1D U-Net model from {model_path}...")
        model.load_state_dict(torch.load(model_path, map_location=device))
    else:
        criterion = nn.MSELoss()
        optimizer = optim.Adam(model.parameters(), lr=0.001)
        epochs = 40
        print(f"Training 1D U-Net for {epochs} epochs...")
        model.train()
        for epoch in range(epochs):
            epoch_loss = 0.0
            for batch_x, batch_y in dataloader:
                batch_x, batch_y = batch_x.to(device), batch_y.to(device)
                
                optimizer.zero_grad()
                outputs = model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item() * batch_x.size(0)
                
            epoch_loss /= len(dataset)
            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"Epoch [{epoch+1}/{epochs}], Loss: {epoch_loss:.6f}")
                
        # Save model
        torch.save(model.state_dict(), model_path)
        print(f"Saved trained model to {model_path}")
            
    # 6. Reconstruct Audio
    print("Reconstructing missing audio packets...")
    reconstructed = reconstruct_audio_overlap_add(model, corrupted, mask, window_size=window_size, hop_size=hop_size, device=device)
    sf.write("reconstructed.wav", reconstructed, sr)
    print("Saved reconstructed audio to reconstructed.wav")
    
    # 7. Calculate Metrics
    snr = calculate_snr(audio, reconstructed, mask)
    rmse = calculate_rmse(audio, reconstructed, mask)
    print(f"\n--- Reconstruction Quality ---")
    print(f"SNR (Signal-to-Noise Ratio): {snr:.2f} dB")
    print(f"RMSE (Root Mean Square Error): {rmse:.4f}")
    print(f"------------------------------\n")
    
    # 8. Visualize and Save Plot
    plot_and_save_comparison(audio, corrupted, reconstructed, mask, sr, filename="waveform_comparison.png")
    print("Pipeline completed successfully!")

if __name__ == "__main__":
    main()
