# Requirements
For this to work you must have pygame-ce installed and not normal pygame as they clash.  
Any pygame files will still run as normal with pygame-ce and it is used with import pygame (same as normal)
## Install:
pip install pygame-ce pyperclip

## Uninstall previous pygame:
pip uninstall pygame

# How to use
Most controls like a normal text editor  
Arrow Keys for navigation  
Copy - ⌘ + c (MacOS) ctrl + c (Windows/Linux)  
Paste - ⌘ + v (MacOS) ctrl + v (Windows/Linux)  
Cut - ⌘ + x (MacOS) ctrl + x (Windows/Linux)  
Select all - ⌘ + a (MacOS) ctrl + a (Windows/Linux)  
Undo - ⌘ + z (MacOS) ctrl + z (Windows/Linux)
Select text - shift + arrow key  
Window is scalable - drag at the edges/also works with tools like rectangle 

## Windows/Linux edits
At the start of KeyDetection.py there is a part that needs to be changed for this to work on Windows or Linux. What you need to do is outlined in the comment.

# Command View
Press ESC to access the Command View - typing "help" will show all commands. All commands should be upper case with "_" between each word  (like in Constants.py).

## Running
to run: Type "run" in the Command View. This will open a new screen and display the output.

## Saving and Opening
To save/open: type save or open in the Command View, enter the file name then the path. Currently files can only be saved to the parent directory of the project.
![alt text](ExampleSaveLocation.png)
For example, you could save anywhere in the Python folder. 
