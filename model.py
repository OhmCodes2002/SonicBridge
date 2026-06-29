import torch
import torch.nn as nn

class AudioAutoencoder1D(nn.Module):
    def __init__(self, window_size=2048):
        super(AudioAutoencoder1D, self).__init__()
        self.window_size = window_size
        
        # Encoder
        self.encoder = nn.Sequential(
            # Input: (B, 1, 2048)
            nn.Conv1d(1, 32, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(32),
            nn.LeakyReLU(0.2, inplace=True),
            
            # (B, 32, 1048) -> (B, 32, 1024)
            nn.Conv1d(32, 64, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(64),
            nn.LeakyReLU(0.2, inplace=True),
            
            # (B, 64, 512)
            nn.Conv1d(64, 128, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(128),
            nn.LeakyReLU(0.2, inplace=True),
            
            # (B, 128, 256)
            nn.Conv1d(128, 256, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(256),
            nn.LeakyReLU(0.2, inplace=True),
        )
        
        # Decoder
        self.decoder = nn.Sequential(
            # (B, 256, 128)
            nn.ConvTranspose1d(256, 128, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(128),
            nn.ReLU(inplace=True),
            
            # (B, 128, 256)
            nn.ConvTranspose1d(128, 64, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(64),
            nn.ReLU(inplace=True),
            
            # (B, 64, 512)
            nn.ConvTranspose1d(64, 32, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(32),
            nn.ReLU(inplace=True),
            
            # (B, 32, 1024)
            nn.ConvTranspose1d(32, 1, kernel_size=15, stride=2, padding=7, output_padding=1),
            # Output: (B, 1, 2048)
            nn.Tanh()  # Audio is normalized between -1 and 1
        )
        
    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

if __name__ == "__main__":
    # Simple shape verification test
    model = AudioAutoencoder1D()
    test_input = torch.randn(8, 1, 2048)
    test_output = model(test_input)
    print("Input shape:", test_input.shape)
    print("Output shape:", test_output.shape)
    assert test_input.shape == test_output.shape, "Shapes do not match!"
    print("Model verification successful!")
