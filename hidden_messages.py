#################################################################
# Hidden message searcher
#
#   Is there hidden messages in songs when played backwards
#   as it is said from years now? This script is to help you
#   to find out what Whisper AI model thinks about the words
#   it analyzes from reversed audio file.
#
#   This script takes one input parameter, either a mp3 file
#   or YouTube link. Then it reverses the audio with FFMPEG
#   and runs ffmpeg with Whisper model to generate transcribe
#   file so you can take a look.
#   
# - Requires ffmpeg and openai whisper model
# - Requires yt-dlp if given YouTube link
# 
#################################################################

import subprocess
import datetime
import sys
from pathlib import Path

# Check if enough args to run the script
if len(sys.argv) <= 1:
    print ("Too few arguments, give filename.mp3 as a first argument. We search hidden messages from this file and generate filename_transcribe.srt of it.")
    exit (0)

# File or YouTube link what we want to reverse and transcribe
INPUT_FILENAME=sys.argv[1]

# =============================== YouTube links =============================================
# Check if input filename is YouTube link. If so, download the file to "tmp.mp3"
# and override INPUT_FILENAME to tmp.mp3
index = INPUT_FILENAME.find("youtu")
if( index != -1 ):
    TMP=INPUT_FILENAME.split('/')
    TMP=TMP[3].split('?')
    MP3_FILENAME=TMP[0] + ".mp3"

    # If file does not exists, download the file with YT-DLP
    if Path(MP3_FILENAME).is_file():
        print ("[" + datetime.datetime.now().strftime("%H:%M:%S") + "] File " + MP3_FILENAME + " already exists, skipping yt-dlp download...")
    else:
        print("[" + datetime.datetime.now().strftime("%H:%M:%S") + "] Got YouTube link. Downloading link to file " + MP3_FILENAME)
        # On INPUT_FILENAME we have YouTube URL so we download it to MP3_FILENAME.mp3
        subprocess.run(["yt-dlp", INPUT_FILENAME, "-o", MP3_FILENAME, "-t", "mp3", "-q"])
    
    INPUT_FILENAME=MP3_FILENAME

REVERSED_FILENAME=Path(INPUT_FILENAME).stem + "_reversed.mp3"
OUTPUT_FILENAME=Path(INPUT_FILENAME).stem + "_transcribe.srt"

# =============================== Reverse file =============================================
# Generate reversed mp3 file
print("\n[" + datetime.datetime.now().strftime("%H:%M:%S") + "] Starting to reverse audio file...")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", INPUT_FILENAME, "-af", "areverse", REVERSED_FILENAME, "-y"])
print("[" +  datetime.datetime.now().strftime("%H:%M:%S") + "] Audio file reversed! Reversed file is named: " + REVERSED_FILENAME + "\n")

# =============================== Generate transcribe ======================================
print("[" + datetime.datetime.now().strftime("%H:%M:%S") + "] Starting to generate transcription with FFMPEG. This take some time...")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", REVERSED_FILENAME, "-vn", "-af",
                 "whisper=model=ggml-large-v3-turbo.bin:language=en:queue=20:destination=" + OUTPUT_FILENAME + ":format=srt",
                 "-f", "null", "-"
                ])
print("[" + datetime.datetime.now().strftime("%H:%M:%S") + "] Transcription generated to file: " + OUTPUT_FILENAME)

# =============================== Print results to user ======================================
print ("\n------------------------ Found messages in reversed audio -------------------------- ")
with open( OUTPUT_FILENAME, "r" ) as file:
    i = -1
    timecode = ""
    for line in file:        
        i = i + 1
        if i == 1:
            timecode = line.rstrip() 
        if i == 2:
            tmp = line.rstrip()
            print (timecode + " \t\t " + tmp)
            
            # Set i to -2 because after the text we print there will be one empty line,
            # so in the beginning of the loop next time we get first -1 on the empty line (because of i = i + 1),
            # 0 for the number row where is the numeric value
            # 1 will be the row with timecode and 2 will be the actual text
            i = -2