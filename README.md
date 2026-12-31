<img width="1884" height="465" alt="image" src="https://github.com/user-attachments/assets/f28dafd4-90ef-47d6-a591-e453ce59c8dd" align="center"/>

# neal.fun's Password Game Solver
Neal.fun's Password Game (https://neal.fun/password-game) Solver programmed in Python.
This program can solve the password game in less than 3 minutes or sometimes even faster, totally depends on real world time.

### Run the program
Requires Python 3.13 or above, install python from their website: https://www.python.org/.
* Requires following modules to be installed:
  
  ```cmd
  pip install playwright requests
  playwright install chromium

Or gets automatically installed on running the program.
* After installation, run `passwordgamesolver.py`:

  ```txt
    ======================================================
    || -------- NEAL.FUN PASSWORD GAME SOLVER --------- ||
    || -------------- MADE BY WILDMONK ---------------- ||
    || ------------ WORKS 99% OF THE TIME ------------- ||
    ======================================================
    
    Type 'help' for valid commands.
    >

Type `run` to run the program or type `run -c [seconds]` replacing seconds with the time in seconds, will close the browser once the password game is solved.

### Features
- Solves the captcha automatically
- Solves wordle
- Solves the Google Maps country guesser (Rule 14)
- Solves YouTube Video URL link (Rule 24)
- Solves Hex Color Code (Rule 28)
- Extinguishes fire immediate
- Feeds Paul the chicken constantly every minute
- Solves Password's length (as well as prime number rule)

**Important Note:** This program may fail (sometimes) due to limitations of YouTube URL mixed with Rule 5 (numbers add up to 25), browser's clock and password's length system along with its prime number requirement. Paul might get starved if the machine forgets to feed it in background processing YouTube video URL. If finding the URL or solving the game takes a lot of time, the program will terminate itself. If any of these things happens, re run the program.
