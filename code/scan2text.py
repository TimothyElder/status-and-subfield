# This script is for taking in TIFF images from the ASA Guide and converting
# them to complete text of each guide. This script requires that the individual
# scans be interleaved in the proper order. In the context of this project,
# this is the very FIRST script to be run if you are starting from scratch with
# the scans. It does require the directory with all the image files.

print("Beginning OCR on JPEGs.....")
import os
import re
import sys

import numpy as np
import pandas as pd

# Libraries for OCR and pre-processing
import pytesseract # python wrapper for tesseract
import cv2         # OpenCV library for python for pre-processing

# Preprocessing functions

# convert to greyscale
def get_grayscale(image):
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# noise removal
def remove_noise(image):
    return cv2.medianBlur(image,5)

# thresholding
def thresholding(image):
    return cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

# dilation
def dilate(image):
    kernel = np.ones((5,5),np.uint8)
    return cv2.dilate(image, kernel, iterations = 1)

# erosion
def erode(image):
    kernel = np.ones((5,5),np.uint8)
    return cv2.erode(image, kernel, iterations = 1)

# opening - erosion followed by dilation
def opening(image):
    kernel = np.ones((5,5),np.uint8)
    return cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)

# canny edge detection
def canny(image):
    return cv2.Canny(image, 100, 200)

# skew correction
def deskew(image):
    coords = np.column_stack(np.where(image > 0))
    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return rotated

# template matching
def match_template(image, template):
    return cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)


os.chdir('path-to/status-and-subfield/data')

for i in os.listdir('scans'):
    if i.startswith('.'):
        pass
    else:
        guide_title = i
        path = os.getcwd() + '/scans/' + i
        print(path)

        print("processing", guide_title, "at", path)

        custom_config = r'--oem 3 --psm 6'                 # loading configurations for tesseract
        f=open("plain_text/" + guide_title + ".txt", "a+") # opening text file to append text to

        number_of_pages = str(len(os.listdir(path)))

        print(number_of_pages + ' pages in directory ' + path)

        list_of_files = os.listdir(path)
        list_of_files.sort(key=lambda f: int(re.sub('\D', '', f)))

        # for index positon, and i in file_list
        for file in list_of_files:

            # load scan with opencv at path + file name
            image = cv2.imread(path+'/'+file)

            # pre-processing with grayscale and thresholding
            gray = get_grayscale(image)
            thresh = thresholding(gray)
            skew = deskew(thresh)

            # passing to pytesseract
            page = pytesseract.image_to_string(skew, config=custom_config)
            print(page)
            f.write(page) # appending text to a text file
            f.write('\n') # writing new line to seperate pages

            sys.stdout.write("\rwriting " + file + " to text file " + guide_title)
            sys.stdout.flush()

        f.close() # closing file
