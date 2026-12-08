# Automated an Etsy shop order fulfillment tracking

## Warning 
If you do not know me, Danny Salib, you won't  be able to set this up out  of the box. This project requires my `.env` and keys. If you know what you're  doing, you can reverse engineer what API keys and keys you need for your own ETSY shop. Use claude or something. 

If you're not technical, ask a technical buddy if they can set this up for you. 

## Windows Setup  

###  Run the following in Windows Command Prompt (CMD) or PowerShell.

#### 1. First, check whether Python is installed:

```powershell
python --version
```

<details>
<summary>TROUBLESHOOTING</summary> 

If that doesn't work, try:

```powershell
py --version
```

2. If Python is not installed, install it using Windows Package Manager (winget):

```powershell
winget install Python.Python.3.14
```

3. Close and reopen your terminal, then verify:


```powershell
python --version
pip --version
```

4. If python is still not recognized, try:

```powershell
py --version
```

You can also install Python and add it to PATH using the official installer:

```powershell
winget install Python.Python.3.14 --override "/quiet InstallAllUsers=1 PrependPath=1 Include_test=0"
```

Recommended: Use the standard winget install command first.

</details>

#### 2. Check whether Git is installed:

```powershell
git --version
```

<details>

<summary> TROUBLESHOOTING </summary>

2. If Git is not installed, install it using winget:

```powershell
winget install --id Git.Git -e
```

3. Close and reopen your terminal, then verify:

```powershell
git --version
```

Note: Git is the command-line tool used to interact with GitHub. You don't need to install a separate GitHub application to clone, commit, push, and pull repositories.

</details>

####  3. Clone the git repo

```powershell
git clone https://github.com/DannySalib/order_fufillment_tracking.git

# open the folder 
cd order_fufillment_tracking
```

#### 4. Create and activate virtual environment

Create the virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

If using Command Prompt (CMD) instead:

```cmd
.venv\Scripts\activate.bat
```

#### 5. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

#### 6. Configure environment variables

Place your `.env` file in the root project directory as well as `data/`. 

### __DO NOT SHARE THIS FILE & FOLDER!!!__

If you __MUST__ send this __CONFIDENTIAL DATA__ use  https://send.env.dev/

Your directory should look like:

```text
order_fufillment_tracking/
├── .venv/
├── .env
├── data/
├── requirements.txt
└── ...
```

#### 7. Run the application

```powershell
python3 ./src/main.py

# if you did not activate environment
./.venv/bin/python3 ./src/main.py
```

