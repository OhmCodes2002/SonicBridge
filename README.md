# SonicBridge 🎧📶

**SonicBridge** is an AI-powered audio processing pipeline that detects and seamlessly reconstructs dropped audio packets in real-time. 

Have you ever had your music or podcast stutter because you walked just a little too far from your phone? That stutter is caused by Bluetooth audio packet loss. SonicBridge uses a Deep Learning model to mathematically interpolate the missing soundwaves and patch the gaps, restoring the audio to its pristine state.

![Waveform Comparison](waveform_comparison.png)

## 🛠️ The Architecture

The pipeline is split into three core components:

### 1. The Bluetooth Simulator (Signal Processing)
Before we can fix the problem, we have to create it. The `simulator.py` module acts as a faulty Bluetooth connection.
- **Input:** A pristine `.wav` audio file (or an auto-generated synthetic signal).
- **The Drop:** The algorithm randomly zeroes out small chunks of the 1D audio array (typically 20-50 milliseconds), perfectly mimicking the exact data loss that occurs during a weak Bluetooth connection.
- **Output:** A corrupted, stuttering audio file and a boolean mask indicating exactly where the drops occurred.

### 2. The AI Reconstructor (1D-CNN Autoencoder)
This is the core engine of the project, built using PyTorch. 
While Convolutional Neural Networks (CNNs) are typically used for 2D image processing, **1D-CNNs** are phenomenal at finding patterns in sequential waveform data.
- **The Encoder:** The model ingests a window of audio (e.g., 2048 samples) and compresses it through multiple 1D Convolutional layers, extracting the underlying "rhythm", frequencies, and spectral features of the music.
- **The Decoder:** Using 1D Transposed Convolutions, the model upsamples the compressed feature map back into the original waveform shape.
- **The Magic:** By training the model on pairs of corrupted audio (input) and pristine audio (target), the Autoencoder learns how to mathematically guess (interpolate) what the missing soundwave should look like based on the context milliseconds before and after the drop.

### 3. The Reconstructor & Visualizer
To ensure the highest possible audio fidelity, SonicBridge doesn't just pass the whole audio through the neural network. 
- **Seamless Patching:** The pipeline uses an overlap-add method to generate predictions, but it *only* uses the AI's predictions to fill the exact locations where the packets were dropped (using the boolean mask). The pristine parts of the audio remain completely untouched.
- **Visualization:** Finally, the pipeline uses Matplotlib to generate a 3-part waveform graph, highlighting the AI-reconstructed audio segments in red.

## 🚀 How to Run

### Prerequisites
Make sure you have Python installed, then install the dependencies:
```bash
pip install -r requirements.txt
```

### Running the Pipeline
Simply run the main pipeline script. If you don't provide an `input.wav`, the script will automatically generate a rich synthetic audio file for testing.

```bash
python pipeline.py
```

**What happens when you run this?**
1. Generates/loads the audio (`input.wav`).
2. Simulates packet loss (`corrupted.wav`).
3. Trains the PyTorch 1D-CNN Autoencoder.
4. Patches the gaps and saves the output (`reconstructed.wav`).
5. Generates the visual comparison (`waveform_comparison.png`).

## 📁 Repository Structure
- `pipeline.py`: The main runner script that ties everything together.
- `model.py`: The PyTorch definition of the 1D Convolutional Autoencoder.
- `simulator.py`: The Bluetooth packet loss simulation algorithm.
- `requirements.txt`: Project dependencies.
