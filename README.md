

# 📘 Setup & Run Guide — Compound T Comparator

Thank you for using the **Compound T Comparator App**.
Please follow these steps to set it up and run smoothly on your computer.

---

## ✅ Step 1 — Install Python

1. Download Python (3.10 or newer) from the official site:
   👉 [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
2. During installation, **check**:

   * ✅ “Add Python to PATH”
   * ✅ “Install pip”
3. After installation, open **Command Prompt** and run:

   ```bat
   python --version
   ```

   You should see something like `Python 3.10.x`.

---

## ✅ Step 2 — Install the App

1. Unzip the project folder (if you received it as a zip).
2. Open the folder — it should contain:

   * `app.py`
   * `requirements.txt`
   * `run_app.bat`

---

## ✅ Step 3 — Install Dependencies

1. Double-click the file **`requirements.txt`** (it lists all libraries needed).
2. In the project folder, hold **Shift + Right Click → “Open Command Window here”**.
3. Run:

   ```bat
   pip install -r requirements.txt
   ```

   This installs Streamlit, Pandas, NumPy, Matplotlib, FPDF2, OpenPyXL, etc.

---

## ✅ Step 4 — Run the App (One Click)

* Double-click **`run_app.bat`**
* Wait a few seconds.
* The app will open automatically in your default browser at:
  👉 [http://127.0.0.1:8501](http://127.0.0.1:8501)

---

## ℹ️ Notes

* If you double-click the launcher again while the app is running, it will **just open the existing browser tab** (no multiple instances).
* To stop the app, simply **close the Command Prompt window** that appears in the background, or close the browser tab.
* If something goes wrong, run this command manually to see errors:

  ```bat
  streamlit run app.py
  ```

---

## 📦 Requirements (already in `requirements.txt`)

```
streamlit
pandas
numpy
matplotlib
openpyxl
fpdf2
```

