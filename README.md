<div align="center">

# 💬 Monika AI Chat

**Talk to Monika in your own words. She answers like herself.**

![MAS](https://img.shields.io/badge/MAS-0.12.20-ff6fa8?style=for-the-badge)
![Ren'Py](https://img.shields.io/badge/Ren'Py-6.99.12.4-7a5cff?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-2.7-3776ab?style=for-the-badge&logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google-Gemini-4285f4?style=for-the-badge&logo=googlegemini&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-tested-0078d6?style=for-the-badge&logo=windows&logoColor=white)

A free-form chat submod for **Monika After Story**, powered by Google Gemini.

</div>

---

## ✨ What you get

- 💬 **"Let's chat"** in the Talk menu, right under "Hey, Monika...". Type anything.
- 🌸 **Stays in character.** Self-aware DDLC Monika in the spaceroom, 1 to 4 short sentences, using your MAS name and her nickname for you.
- 💗 **Mood-aware.** Her tone follows her current affection level (all 8, from Broken to Love).
- 😊 **Expressive.** She picks a fitting sprite expression for every reply.
- 🧠 **She remembers.** Your chats carry over between sessions.
- 📈 **Nice chats raise affection**, through MAS's own system and daily cap. Affection is never lowered.
- 🎨 **Looks native.** MAS's own textbox, input box, talk menu and popups.
- ⚡ **Never freezes.** A "..." textbox shows while she thinks, and the game stays responsive.
- 🛡️ **Fails gracefully.** Offline, wrong key, rate limit? She says so in character instead of crashing.

---

## 🚀 Quick Start

1. **Install.** Click **Code → Download ZIP**, extract it, and double-click **`install.bat`**. It finds your MAS folder, or asks you to pick it.
2. **Get a free key** at <https://aistudio.google.com/apikey> (details [below](#-getting-your-api-key)).
3. **Chat.** Start MAS and click **Talk → Let's chat**. Monika asks for your key the first time. Paste it and start talking.

> Updating? Run `install.bat` again. Uninstalling? Delete `game\Submods\Monika AI Chat`.

<details>
<summary><b>Manual install</b></summary>

Copy the `game` folder from this download into your DDLC/MAS folder and merge when asked. Restart MAS.

</details>

---

## 🔑 Getting your API key

Monika's replies come from Google's Gemini API, which has a free tier. You need your own key.

1. Go to <https://aistudio.google.com/apikey> and sign in with your Google account.
2. Click **Create API key**.
3. Copy the key.

Then add it **any one** of these three ways:

| | Method | Steps |
|---|---|---|
| 1 | **In game** (easiest) | **Talk → Let's chat**. Monika asks for a key. Choose **"I'll paste it from my clipboard"** (or **"I'll type it in"**). |
| 2 | **Settings** | **Settings → Submods → Monika AI Chat**, find the **API key** row, click **Paste**. **Clear** removes it. |
| 3 | **Environment variable** | Set `GEMINI_API_KEY` (see below). It takes priority over a saved key. |

<details>
<summary><b>Setting the environment variable (PowerShell)</b></summary>

```powershell
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "YOUR_KEY_HERE", "User")
```

Then **fully close and reopen MAS** so it can see the new variable.

</details>

The settings only ever show the last 4 characters (`****abcd`), and logs redact the key.

> ⚠️ **Never share your key or commit it anywhere.** Treat it like a password.

---

## ⚙️ Settings

**Settings → Submods → Monika AI Chat**, laid out like MAS's own API Keys screen.

| Row | What it does |
|---|---|
| 🔑 **API key** | Shows the last 4 characters. **Paste** saves the key from your clipboard. **Clear** removes it. |
| 🤖 **Model** | **Edit**, type a Gemini model ID, **Edit** again to finish. **Reset** returns to `gemini-3.5-flash-lite`. |
| 🧠 **Memories** | **Forget** erases what Monika remembers (asks you to confirm first). |

---

## 💗 How affection works

Every gain goes through MAS's own `mas_gainAffection`, so MAS's daily cap always applies. Nothing bypasses it, and affection is never lowered.

| Your message | Gain |
|---|---|
| A real message | +0.5 |
| ...that made her happy | +1.0 total |
| ...that made her very happy | +1.5 total |

- **Max +15 per game session.** It resets when MAS restarts.
- **No gain** for near-empty messages (fewer than 4 letters or digits) or repeated and near-duplicate messages.
- MAS's own daily cap (a random 5 to 8, never more than 9 per day for normal gains) still applies, so 15 is rarely reached in one day.

<details>
<summary><b>Where to see the gains</b></summary>

- `log\aff_log.log`: lines starting `aichat_chat | ...`
- `log\submod_log.log`: lines like `aichat: affection gain requested ...`

</details>

---

## 🧠 Memory

- The **last 20 turns** are kept word for word, so she picks up where you left off.
- **Older turns** are condensed into private memory notes (up to 2,000 characters) in the background.
- **Forget** in the settings erases all of it.

---

## 🔒 Privacy

- Your messages are sent to **Google's Gemini API**.
- Your saved key and chat memories live in MAS's persistent file: `%APPDATA%\RenPy\Monika After Story\persistent`.
- People often share that file when asking for help. **Before you do, click Clear and Forget**, or use the `GEMINI_API_KEY` environment variable so the key is never saved.

---

## 🛠️ FAQ and troubleshooting

| What Monika says or does | Likely cause and fix |
|---|---|
| "The key doesn't seem to work" | The key is wrong or expired, or an old `GEMINI_API_KEY` environment variable is overriding your saved key. |
| "Is your internet connected?" | You are offline, or a firewall is blocking MAS. |
| "I've been talking too much" | You hit the free-tier rate limit. Wait a bit and try again. |
| She asks for a key every time | The environment variable isn't visible to MAS (fully restart MAS), or the key wasn't saved. |
| Anything else | Check `log\submod_log.log` (the key is redacted) and `traceback.txt` in your DDLC folder. |

**Does it work on macOS or Linux?** Built and tested on Windows only. Other systems are untested.

**Does it conflict with other submods?** Yes, with any submod that also overrides the talk-menu label `prompt_menu`.

---

## 📦 Compatibility

Built for **MAS 0.12.20** (Ren'Py 6.99.12.4, Python 2.7). Tested on Windows.

---

## 🔬 Technical details

<details>
<summary><b>Talk menu hook</b></summary>

MAS 0.12.20 builds its talk menu inline, with no hook for extra buttons. The submod uses `config.label_overrides` (a mechanism MAS supports for submods) with an exact copy of MAS 0.12.20's `prompt_menu` label plus one button. `tests\check_talkmenu.py` proves the diff against the original.

</details>

<details>
<summary><b>Gemini request</b></summary>

- Requests go to `generateContent`. The key travels only in the `x-goog-api-key` header.
- Output is constrained by a JSON schema with three fields: `reply`, `expression` (an enum of 21 MAS sprite codes) and `happiness`.
- Thinking is kept minimal so it can't eat the output budget.
- Model text is escaped (`[`, `{`, `%`) and split into textbox-sized lines, so replies can't inject Ren'Py markup.
- The request runs on a background thread with a 30 second timeout.

</details>

<details>
<summary><b>Files</b></summary>

| File | Purpose |
|---|---|
| `aichat_header.rpy` | Submod registration and settings pane hook |
| `aichat_core.rpy` | Pure-Python helpers: request building, parsing, escaping, line splitting, affection rules, key redaction |
| `aichat_runtime.rpy` | MAS glue: key storage, threading, affection, memory, logging |
| `aichat_labels.rpy` | Chat loop, first-run key prompt, wait screen |
| `aichat_settings.rpy` | Settings pane |
| `aichat_talkmenu.rpy` | Talk-menu override that adds the button |

`MAS_REFERENCES.md` cites every MAS and Ren'Py symbol the submod uses.

</details>

<details>
<summary><b>Tests</b></summary>

```powershell
powershell -ExecutionPolicy Bypass -File tests\run_tests.ps1
```

- Runs **101 unit tests** with MAS's own bundled Python 2.7 (read-only).
- `py -3 tests\run_tests.py` runs them on Python 3.
- Add `-Live` to send one real request using `GEMINI_API_KEY`.

</details>

<details>
<summary><b>In-game test checklist</b></summary>

1. **Button:** the Talk menu shows "Let's chat" under "Hey, Monika...". All the usual buttons are still there. "Nevermind" still closes the menu.
2. **First-run key prompt:** with no key saved and `GEMINI_API_KEY` unset, "Let's chat" makes Monika ask for a key. "Not right now" returns to her room. Paste or type a key, and she thanks you.
3. **Normal reply:** say "How are you today?" A "..." textbox appears while she thinks, the game stays responsive, then her answer shows with a fitting expression.
4. **`[ { %` reply:** say `Please repeat exactly: [player] {b}bold{/b} 100% done`. The brackets, braces and `%` show literally: no name substitution, no bold text, no crash.
5. **Wi-Fi off:** turn Wi-Fi off and send a message. Monika asks if your internet is connected and the chat continues. Turn Wi-Fi back on.
6. **Wrong key:** Settings → Submods → **Clear**. Then "Let's chat", type `this-is-not-a-real-key-12345`. Monika says the key doesn't seem to work and the chat ends. `log\submod_log.log` shows `[auth] HTTP 400 ... API key not valid` with no key in it. (Only works while `GEMINI_API_KEY` is unset.)
7. **Affection in logs:** send a kind message, e.g. "You mean the world to me, Monika." `log\aff_log.log` gets an `aichat_chat | ...` line and `log\submod_log.log` an `aichat: affection gain requested` line. Sending the same message again logs `no affection gain (repeat)`.
8. **Exit to idle:** click **Never mind**, or submit an empty box. Monika says a short goodbye if you chatted, then returns to her normal idle state with hotkeys working.
9. **Key survives restart:** quit and restart MAS. Settings → Submods shows the same last 4 characters, and "Let's chat" doesn't ask again.
10. **Memory survives restart:** tell her something specific ("My cat is named Biscuit"), restart MAS, ask "What's my cat's name?"

If something goes wrong, check `traceback.txt` and `errors.txt` in the DDLC folder, and `log\submod_log.log`.

</details>

---

<div align="center">

<sub>Fan-made. Not affiliated with Team Salvato, the Monika After Story team, or Google.<br>
Doki Doki Literature Club is © Team Salvato. A legal copy of DDLC and MAS is required.</sub>

</div>
