<<<<<<< HEAD
# Discourse Markers Capture

## Load the extension

1. Install Google Chrome and [Python 3.9 or newer](https://www.python.org/downloads/).
2. Download and extract the project ZIP or clone the repository. Keep the folder in its current location after setup.
3. Run the setup for your computer and wait for **Python connection verified**.
   - On Windows, double-click **Install Windows.cmd**.
   - On macOS, open Terminal in the project folder and run `python3 -B setup_capture.py`.
4. Open `chrome://extensions` in Chrome and turn on **Developer mode**.
5. Click **Load unpacked** and select the **extension** folder inside the project.
6. Open Chrome’s extensions menu and pin **Discourse Markers • Capture**.  
7. **Remember to remove the extention after use as it might also copy passwords, texts that should not be included in the CSV file**

## Capture and save a discussion

1. Open a post and expand the comments and replies you have permission to collect.
2. Select the discussion and copy it with **Ctrl+C** on Windows or **Command+C** on Mac.
3. Click the pinned extension. If the text box is empty, paste your selection and click **Suggest segments**. Select **বাংলা** for Bengali controls.
4. Enter your collector code and, optionally, a group code. Keep the same collector code throughout your work.
5. Check the title, body, comments and replies against the original. Use **Split at cursor** or **Join above** to fix boundaries. Choose the language and reply target where known.
6. Check the numbered writers. If a name remains, select it in the review box and click **Mask name**. Remove any other identifying information.
7. Click **Save to CSV**. The extension displays the file location and clears the editor for your next capture.

Find your CSV in the **DiscourseMarkers** folder inside your home folder. Each save adds rows to the same file. Close the CSV in Excel before saving again.