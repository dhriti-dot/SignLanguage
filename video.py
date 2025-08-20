import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import speech_recognition as sr
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.probability import FreqDist
import nltk
nltk.download('punkt_tab')

# Global variables
recognizer = sr.Recognizer()
microphone = sr.Microphone()
stop_flag = False
transcript = ""

# Function to handle speech recognition in real-time
def recognize_speech():
    global stop_flag, transcript

    with microphone as source:
        recognizer.adjust_for_ambient_noise(source)
        while not stop_flag:
            try:
                audio = recognizer.listen(source, timeout=5)
                text = recognizer.recognize_google(audio)
                transcript += f"{text} "
                update_transcript_display()
            except sr.WaitTimeoutError:
                continue
            except Exception as e:
                transcript_box.insert(tk.END, f"[Error: {e}]\n")
                break

# Function to update the transcript display in the GUI
def update_transcript_display():
    transcript_box.delete(1.0, tk.END)
    transcript_box.insert(tk.END, transcript)

# Function to summarize the transcript
def summarize_transcript():
    sentences = sent_tokenize(transcript)
    if len(sentences) <= 2:
        summary_box.delete(1.0, tk.END)
        summary_box.insert(tk.END, transcript)
        return

    # Tokenize and calculate word frequency
    words = word_tokenize(transcript.lower())
    fdist = FreqDist(words)

    # Score sentences by summing frequencies of their words
    sentence_scores = {
        sentence: sum(fdist[word.lower()] for word in word_tokenize(sentence))
        for sentence in sentences
    }

    # Select the top 30% of sentences
    top_sentences = sorted(sentence_scores, key=sentence_scores.get, reverse=True)
    summary_sentences = top_sentences[:max(1, len(top_sentences) // 3)]
    summary = " ".join(summary_sentences)

    summary_box.delete(1.0, tk.END)
    summary_box.insert(tk.END, summary)

# Function to start speech recognition
def start_recognition():
    global stop_flag, transcript
    stop_flag = False
    transcript = ""
    transcript_box.delete(1.0, tk.END)
    summary_box.delete(1.0, tk.END)

    # Start recognition thread
    threading.Thread(target=recognize_speech, daemon=True).start()

# Function to stop speech recognition
def stop_recognition():
    global stop_flag
    stop_flag = True

# GUI Application
def start_gui():
    global transcript_box, summary_box

    # Create main window
    root = tk.Tk()
    root.title("Real-Time Speech-to-Text and Summarization")
    root.geometry("800x600")

    # Start and Stop Buttons
    start_button = tk.Button(root, text="Start", font=("Arial", 12), command=start_recognition)
    start_button.pack(pady=10)
    stop_button = tk.Button(root, text="Stop", font=("Arial", 12), command=stop_recognition)
    stop_button.pack(pady=10)

    # Transcript Section
    tk.Label(root, text="Transcript", font=("Arial", 14)).pack(pady=5)
    transcript_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=15, width=80)
    transcript_box.pack(pady=5)

    # Summarize Button
    summarize_button = tk.Button(root, text="Summarize", font=("Arial", 12), command=summarize_transcript)
    summarize_button.pack(pady=10)

    # Summary Section
    tk.Label(root, text="Summary", font=("Arial", 14)).pack(pady=5)
    summary_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=8, width=80)
    summary_box.pack(pady=5)

    # Run the application
    root.mainloop()

if __name__ == "__main__":
    start_gui()