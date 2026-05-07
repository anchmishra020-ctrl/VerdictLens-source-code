# 🚀 VerdictLens: The "5-Year-Old" Setup Guide

Don't worry if you're not a programmer! Setting up VerdictLens is super easy. Just follow these steps one by one, like a recipe. 

---

## 🛠️ Step 1: Install the Required Tools

Before we start, you just need two free programs installed on your computer:

1. **Get Docker**: 
   - Go to [Docker's Website](https://www.docker.com/products/docker-desktop/) and download "Docker Desktop" for your computer. 
   - Install it and keep it running in the background (you'll see a little whale icon 🐳).
   
2. **Get Ollama** (This is the AI brain 🧠): 
   - Go to [Ollama's Website](https://ollama.com/) and download it.
   - Install it just like a normal app.

---

## ⬇️ Step 2: Download the AI Brain (Mistral)

Now we need to tell Ollama to download the "Mistral" AI model.

1. Open your computer's **Terminal** (Search for "Command Prompt" or "PowerShell" on Windows, or "Terminal" on Mac).
2. Copy and paste this exact command, then hit **Enter**:
   ```bash
   ollama pull mistral
   ```
3. *Wait a few minutes while it downloads. It will say "success" when it's done!*

---

## 🏗️ Step 3: Start VerdictLens!

Now, let's turn on the VerdictLens app.

1. Keep that **Terminal** window open.
2. Make sure you are inside the folder where all the VerdictLens files are.
3. Copy and paste this exact command to build the app, then hit **Enter**:
   ```bash
   docker build -t verdictlens .
   ```
   *(This might take a few minutes as it downloads all the OCR tools. Grab a snack! 🍪)*

4. Once that finishes, copy and paste this command to start the app, then hit **Enter**:
   ```bash
   docker run -p 7860:7860 verdictlens
   ```

---

## 🎉 Step 4: You're Done!

1. Open your favorite web browser (like Chrome, Safari, or Edge).
2. Go to this exact address:
   👉 **http://localhost:7860**

**Boom!** 💥 VerdictLens is now running locally on your computer. You can start uploading your PDFs!

---

### 🛑 How to Stop It
When you are done using VerdictLens, go back to that Terminal window and press **`Ctrl + C`** on your keyboard to turn it off.
