"""
Handwriting Data Collection Script
This script helps users collect handwriting samples for each character (A-Z, a-z, 0-9, symbols).
It will prompt the user to write each character on paper, take a photo, and save the image.
"""
import os
from PIL import Image

CHARACTERS = [
    'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
    'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z',
    '0','1','2','3','4','5','6','7','8','9',
    '!','@','#','$','%','^','&','*','(',')','-','_','=','+','[',']','{','}',';',':','"','\'','<','>','.',',','?','/'
]

DATA_DIR = "handwriting_samples"
os.makedirs(DATA_DIR, exist_ok=True)

def collect_samples():
    print("Please write each character on a separate piece of paper, take a clear photo, and save it as a PNG file.")
    print(f"Save each image as <character>.png in the '{DATA_DIR}' folder.")
    print("Example: A.png, b.png, 1.png, @.png")
    print("You can skip characters you don't want to include.")
    print("Once done, press Enter to continue.")
    input()
    print("Images should be placed in:", DATA_DIR)
    print("Next step: Preprocessing images.")

if __name__ == "__main__":
    collect_samples()
