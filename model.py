import torch
import torch.nn as nn

class UNet1D(nn.Module):
    def __init__(self, window_size=2048):
        super(UNet1D, self).__init__()
        self.window_size = window_size
        
        # Encoder
        self.enc1 = nn.Sequential(
            # Input: (B, 1, 2048) -> Output: (B, 32, 1024)
            nn.Conv1d(1, 32, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(32),
            nn.LeakyReLU(0.2, inplace=True)
        )
        self.enc2 = nn.Sequential(
            # Input: (B, 32, 1024) -> Output: (B, 64, 512)
            nn.Conv1d(32, 64, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(64),
            nn.LeakyReLU(0.2, inplace=True)
        )
        self.enc3 = nn.Sequential(
            # Input: (B, 64, 512) -> Output: (B, 128, 256)
            nn.Conv1d(64, 128, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(128),
            nn.LeakyReLU(0.2, inplace=True)
        )
        self.enc4 = nn.Sequential(
            # Input: (B, 128, 256) -> Output: (B, 256, 128)
            nn.Conv1d(128, 256, kernel_size=15, stride=2, padding=7),
            nn.BatchNorm1d(256),
            nn.LeakyReLU(0.2, inplace=True)
        )
        
        # Decoder
        self.dec1 = nn.Sequential(
            # Input: (B, 256, 128) -> Output: (B, 128, 256)
            nn.ConvTranspose1d(256, 128, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(128),
            nn.ReLU(inplace=True)
        )
        self.dec2 = nn.Sequential(
            # Input: dec1 (128) + enc3 (128) = 256 -> Output: (B, 64, 512)
            nn.ConvTranspose1d(256, 64, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(64),
            nn.ReLU(inplace=True)
        )
        self.dec3 = nn.Sequential(
            # Input: dec2 (64) + enc2 (64) = 128 -> Output: (B, 32, 1024)
            nn.ConvTranspose1d(128, 32, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.BatchNorm1d(32),
            nn.ReLU(inplace=True)
        )
        self.dec4 = nn.Sequential(
            # Input: dec3 (32) + enc1 (32) = 64 -> Output: (B, 1, 2048)
            nn.ConvTranspose1d(64, 1, kernel_size=15, stride=2, padding=7, output_padding=1),
            nn.Tanh()
        )
        
    def forward(self, x):
        # Encoder (Save intermediate features for skip connections)
        e1 = self.enc1(x)
        e2 = self.enc2(e1)
        e3 = self.enc3(e2)
        e4 = self.enc4(e3)
        
        # Decoder with Skip Connections (concatenating along channel dimension)
        d1 = self.dec1(e4)
        d1_cat = torch.cat((d1, e3), dim=1)
        
        d2 = self.dec2(d1_cat)
        d2_cat = torch.cat((d2, e2), dim=1)
        
        d3 = self.dec3(d2_cat)
        d3_cat = torch.cat((d3, e1), dim=1)
        
        d4 = self.dec4(d3_cat)
        
        return d4

if __name__ == "__main__":
    # Simple shape verification test
    model = UNet1D()
    test_input = torch.randn(8, 1, 2048)
    test_output = model(test_input)
    print("Input shape:", test_input.shape)
    print("Output shape:", test_output.shape)
    assert test_input.shape == test_output.shape, "Shapes do not match!"
    print("Model verification successful!")
