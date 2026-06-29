import numpy as np
import librosa
import soundfile as sf
import argparse
import os

def simulate_packet_loss(audio_data, sample_rate, loss_rate=0.10, min_gap_ms=20, max_gap_ms=50):
    """
    Simulates Bluetooth packet loss by zeroing out random chunks of audio.
    
    Args:
        audio_data (np.ndarray): 1D array of audio samples.
        sample_rate (int): The sampling rate of the audio.
        loss_rate (float): Approximate percentage of the audio to drop.
        min_gap_ms (int): Minimum gap duration in milliseconds.
        max_gap_ms (int): Maximum gap duration in milliseconds.
        
    Returns:
        corrupted_audio (np.ndarray): The audio with zeroed out gaps.
        mask (np.ndarray): 1D boolean array (1 for kept, 0 for dropped).
    """
    corrupted_audio = audio_data.copy()
    mask = np.ones_like(audio_data, dtype=np.float32)
    
    n_samples = len(audio_data)
    min_gap_samples = int((min_gap_ms / 1000.0) * sample_rate)
    max_gap_samples = int((max_gap_ms / 1000.0) * sample_rate)
    
    # Target number of samples to drop
    target_drop_samples = int(n_samples * loss_rate)
    dropped_samples = 0
    
    # Randomly select drop positions until we reach the target drop rate
    while dropped_samples < target_drop_samples:
        gap_len = np.random.randint(min_gap_samples, max_gap_samples + 1)
        # Choose a random start position
        if n_samples - gap_len <= 0:
            break
        start_idx = np.random.randint(0, n_samples - gap_len)
        
        # Zero out the chunk in the audio and the mask
        corrupted_audio[start_idx : start_idx + gap_len] = 0.0
        mask[start_idx : start_idx + gap_len] = 0.0
        
        dropped_samples += gap_len
        
    return corrupted_audio, mask

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate Bluetooth audio packet loss.")
    parser.add_argument("input_wav", type=str, help="Path to the input pristine WAV file.")
    parser.add_argument("--output_wav", type=str, default="corrupted.wav", help="Path to save the corrupted WAV file.")
    parser.add_argument("--loss_rate", type=float, default=0.10, help="Fraction of audio to drop (default: 0.10).")
    args = parser.parse_args()
    
    if not os.path.exists(args.input_wav):
        print(f"Error: Input file '{args.input_wav}' does not exist.")
        exit(1)
        
    # Load audio
    print(f"Loading {args.input_wav}...")
    audio, sr = librosa.load(args.input_wav, sr=22050, mono=True)
    
    # Simulate packet loss
    print("Simulating packet loss...")
    corrupted, mask = simulate_packet_loss(audio, sr, loss_rate=args.loss_rate)
    
    # Save output
    sf.write(args.output_wav, corrupted, sr)
    print(f"Saved corrupted audio to {args.output_wav}")
    print(f"Actual loss rate: {1.0 - np.mean(mask):.2%}")
