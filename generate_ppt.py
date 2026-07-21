from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

prs = Presentation()

# Slide 1: Title
slide_layout = prs.slide_layouts[0] # Title slide
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]

title.text = "DESIGN AND DEVELOPMENT OF AN AI-POWERED AUDIO PROCESSING PIPELINE USING 1D-CNN AUTOENCODERS"
subtitle.text = "SonicBridge\n\nA summer internship project submitted in partial fulfillment of the requirements for the award of the degree of\nMASTER OF COMPUTER APPLICATIONS\n\nby\nPRAKHAR SRIVASTAVA\n(205124067)\n\nDEPARTMENT OF COMPUTER APPLICATIONS\nNATIONAL INSTITUTE OF TECHNOLOGY\nTIRUCHIRAPALLI-620015\nJUNE 2026"

# Slide 2: Bonafide Certificate
slide_layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "BONAFIDE CERTIFICATE"
tf = slide.placeholders[1].text_frame
tf.text = "This is to certify that the project entitled \"Design and Development of an AI-Powered Audio Processing Pipeline using 1D-CNN Autoencoders\" submitted by Prakhar Srivastava (205124067) in partial fulfillment of the requirements for the award of the degree of Master of Computer Applications of the National Institute of Technology, Tiruchirappalli, is a bonafide record of the work carried out by the student under my guidance during the academic year 2025–2026.\n\nThe project was completed as part of the Summer Internship under the guidance of Dr. Vinay Raj, Department of Computer Applications, National Institute of Technology Tiruchirappalli.\n\nDr. S. Dominic                           Dr. Vinay Raj\nHead of the Department                   Project Guide\n\nProject Viva-voce held on ......................\n\nInternal Examiner                        External Examiner"

# Slide 3: Abstract
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "ABSTRACT"
tf = slide.placeholders[1].text_frame
tf.text = "The rapid advancement of Artificial Intelligence and Deep Learning has significantly transformed digital signal processing. Recent developments have demonstrated remarkable capabilities in understanding sequential data and generating missing information. \n\nThis project presents the design and development of SonicBridge, an AI-powered audio processing pipeline that leverages PyTorch and 1D-CNN Autoencoders to simulate and reconstruct lost Bluetooth audio packets. Unlike conventional methods that rely on simple interpolation or silence, the proposed system dynamically generates missing soundwaves, maintaining contextual continuity. \n\nThe application follows a modern architecture utilizing Python, Librosa, and PyTorch. A key feature is the 1D-CNN which acts as a state-driven interpolator, filling gaps exactly where the simulated drops occurred using an overlap-add patching technique, ensuring pristine sections remain untouched."

# Slide 4: Acknowledgement
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "ACKNOWLEDGEMENT"
tf = slide.placeholders[1].text_frame
tf.text = "The successful completion of this project would not have been possible without the guidance, encouragement, and support of several individuals.\n\nI express my sincere gratitude to Dr. Vinay Raj, Department of Computer Applications, National Institute of Technology Tiruchirappalli, for providing me with the opportunity to undertake this project under his valuable guidance.\n\nI would also like to express my heartfelt gratitude to Dr. S. Dominic, Head of the Department, Department of Computer Applications, National Institute of Technology Tiruchirappalli, for providing the necessary facilities and an excellent academic environment to carry out this project successfully.\n\nFinally, I express my deepest gratitude to my parents and family members for their unconditional love, continuous encouragement, and unwavering support throughout my academic journey.\n\nPrakhar Srivastava\n(205124067)"

# Slide 5: Introduction
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "1. INTRODUCTION"
tf = slide.placeholders[1].text_frame
tf.text = "A. INTRODUCTION TO ARTIFICIAL INTELLIGENCE IN SIGNAL PROCESSING\nThe rapid advancement of Artificial Intelligence has transformed numerous industries by enabling intelligent automation and data-driven decision making. By leveraging 1D Convolutional Neural Networks (CNNs), modern AI systems can reconstruct lost signals.\n\nB. MOTIVATION\nBluetooth audio packet loss causes stuttering and degraded user experiences. While conventional methods exist, very few offer a seamless experience. This project was motivated by the desire to create an intelligent audio pipeline that offers realistic reconstructions.\n\nC. PROJECT OVERVIEW\nSonicBridge is an AI-powered audio processing pipeline that detects and seamlessly reconstructs dropped audio packets in real-time. It uses an overlap-add method to generate predictions, keeping pristine audio intact."

# Slide 6: Problem Definition and Description
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "2. PROBLEM DEFINITION AND DESCRIPTION"
tf = slide.placeholders[1].text_frame
tf.text = "A. PROBLEM DEFINITION\nThe primary objective of this project is to design and develop an AI-Powered Audio Pipeline that provides seamless audio reconstruction using PyTorch and 1D-CNN Autoencoders. The platform aims to simulate dropped packets and interpolate missing soundwaves mathematically.\n\nB. PROBLEM DESCRIPTION\nIn today's digital age, Bluetooth connections often suffer from interference, causing chunks of audio to drop (typically 20-50ms). Existing systems usually just mute these gaps or perform basic linear interpolation, which fails to replicate the complex nature of real audio. The emergence of 1D-CNNs offers an effective solution to these challenges, understanding the underlying rhythm and spectral features."

# Slide 7: System Analysis
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "3. SYSTEM ANALYSIS"
tf = slide.placeholders[1].text_frame
tf.text = "A. PACKAGES SELECTED\n• MACHINE LEARNING: PyTorch for the 1D-CNN Autoencoder.\n• SIGNAL PROCESSING: Librosa and Soundfile for loading and saving WAV files.\n• VISUALIZATION: Matplotlib for generating waveform comparisons.\n\nB. RESOURCES REQUIRED\n• Human Resources: One Developer (Intern)\n• Environmental Resources: Laptop with modern specifications, Visual Studio Code, Python.\n\nC. FEASIBILITY STUDY\n• Technical-Feasibility: High, using open-source libraries.\n• Operational-Feasibility: Simple script execution via CLI.\n• Economic-Feasibility: Highly economical, tools are free of cost."

# Slide 8: System Design
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "4. SYSTEM DESIGN"
tf = slide.placeholders[1].text_frame
tf.text = "A. OVERALL SYSTEM ARCHITECTURE\n• Simulator: Generates synthetic audio or loads pristine WAV, and creates faulty Bluetooth connection by zeroing out 20-50ms chunks.\n• AI Reconstructor (1D-CNN): Built using PyTorch. Ingests a window of audio, extracts underlying rhythm through the Encoder, and upsamples back through the Decoder.\n• Visualizer & Patcher: Overlap-add patching seamlessly replaces only the corrupted packets.\n\nB. PIPELINE WORKFLOW\nInput Audio -> Corrupted Audio + Mask -> AudioWindowDataset -> DataLoader -> 1D-CNN Model -> Reconstructed Output -> Waveform Plotting."

# Slide 9: Implementation
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "5. IMPLEMENTATION"
tf = slide.placeholders[1].text_frame
tf.text = "A. Packet Loss Simulation (simulator.py)\nThe algorithm randomly zeroes out small chunks of the 1D audio array, perfectly mimicking Bluetooth data loss.\n\nB. Neural Network Architecture (model.py)\nThe core engine uses a PyTorch `nn.Module`. \n• Encoder: Conv1d, BatchNorm1d, LeakyReLU\n• Decoder: ConvTranspose1d, BatchNorm1d, ReLU, Tanh\n\nC. AI Reconstruction Workflow (pipeline.py)\nBy training the model on pairs of corrupted audio and pristine audio, it minimizes MSELoss using the Adam optimizer."

# Slide 10: Testing & User Manual
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "6. TESTING & 7. USER MANUAL"
tf = slide.placeholders[1].text_frame
tf.text = "A. TESTING\n• Unit Testing: Tensor shape verification in `model.py`.\n• Integration Testing: End-to-end pipeline execution testing the interactions between `simulator.py`, `model.py`, and `pipeline.py`.\n\nB. USER MANUAL\n• Hardware Requirements: Modern CPU (Intel i5/AMD Ryzen 5), 4GB RAM.\n• Software Requirements: Python 3.11+, PyTorch, Librosa.\n• Installation Procedure: `pip install -r requirements.txt`\n• Experimental Results: The pipeline successfully detects gaps, patches them with AI predictions, and outputs a 3-part waveform comparison."

# Slide 11: Conclusion
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "8. CONCLUSION"
tf = slide.placeholders[1].text_frame
tf.text = "The SonicBridge AI-Powered Audio Processing Pipeline was successfully designed and developed to provide intelligent, automated audio reconstruction using modern AI technologies.\n\nUnlike conventional tools, the system dynamically reconstructs audio based on the signal's context using 1D-CNNs. This significantly improves the quality of the audio experience when dealing with packet loss.\n\nThe project successfully demonstrates the practical application of Deep Learning in the digital signal processing domain. Future enhancements could include real-time streaming support and deployment to edge devices."

prs.save("SonicBridge_Report.pptx")
print("Presentation generated successfully!")
