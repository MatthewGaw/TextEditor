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

## Windows/Linux edits
At the start of KeyDetection.py there is a part that needs to be changed for this to work on Windows or Linux. What you need to do is outlined in the comment.

# Command Veiw
Press ESC to accses the Command Veiw - tpyeing "help" will show all commands. All commands should be upper case with "_" between each word  (like in Constants.py).

## Running
to run: Type "run" in the Command Veiw. This launches your code as a separate process; its output/errors will appear in the terminal you launched the editor from. (Output inside the pygame window will come soon)

## Saving and Opening
To save/open: type save or open in the Command Veiw, enter the file name then the path. Currently files can only be saved to the parent directory of the project.
![alt text](ExampleSaveLocation.png)
For example could save anywhere in the Python folder. 
