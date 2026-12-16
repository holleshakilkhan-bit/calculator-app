# 🧮 Full-Stack Calculator App

A full-stack calculator web app by [Shakil Khan](https://github.com/holleshakilkhan-bit) — built with **Python (Flask) + SQLite** on the backend and **HTML, CSS, JavaScript** on the frontend.

## ✨ Features

- ➕➖✖️➗ Basic operations: add, subtract, multiply, divide
- % Modulus and ^ power operations
- 🕘 Calculation history saved in SQLite database
- 🔒 Safe expression evaluation (no `eval()` — uses Python `ast`)
- 🔌 REST API (JSON)
- 📱 Clean, responsive calculator UI

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| API | REST (JSON) |

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/calculate` | Calculate `{"expression": "25*4+100/2"}` |
| GET | `/api/history` | Last 20 calculations |
| DELETE | `/api/history` | Clear history |

## 🚀 How to run

```bash
git clone https://github.com/holleshakilkhan-bit/calculator-app.git
cd calculator-app
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## 📁 Project Structure

```
calculator-app/
├── app.py            # Flask backend + REST API + frontend
├── requirements.txt  # Flask
├── .gitignore
└── README.md
```

---

<p align="center">Made with ❤️ by <a href="https://github.com/holleshakilkhan-bit">Shakil Khan</a> · Jessore, Bangladesh 🇧🇩</p>
