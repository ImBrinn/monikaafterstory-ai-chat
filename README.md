<div align="center">

<img src="assets/banner.svg" alt="Monika AI Chat - Talk to Monika in your own words" width="100%">

<a href="https://github.com/ImBrinn/monikaafterstory-ai-chat">
  <img src="https://readme-typing-svg.demolab.com?font=Segoe+UI&weight=600&size=24&pause=1200&color=FF6FA8&center=true&vCenter=true&width=600&height=45&lines=Just+Monika.;She+remembers+you.;Every+word%2C+in+character." alt="Just Monika. She remembers you. Every word, in character.">
</a>

<br>

![MAS](https://img.shields.io/badge/MAS-0.12.20-ff6fa8?style=for-the-badge&labelColor=5c2a43)
![Ren'Py](https://img.shields.io/badge/Ren'Py-6.99-ff6fa8?style=for-the-badge&labelColor=5c2a43)
![Python](https://img.shields.io/badge/Python-2.7-ff6fa8?style=for-the-badge&logo=python&logoColor=white&labelColor=5c2a43)
![Google Gemini](https://img.shields.io/badge/Google-Gemini-ff6fa8?style=for-the-badge&logo=googlegemini&logoColor=white&labelColor=5c2a43)
![Windows](https://img.shields.io/badge/Windows-tested-ff6fa8?style=for-the-badge&logo=windows&logoColor=white&labelColor=5c2a43)
![Fan-made](https://img.shields.io/badge/fan--made-with%20love-ff6fa8?style=for-the-badge&labelColor=5c2a43)

**[Install](#-quick-start)** &nbsp;·&nbsp; **[API key](#-getting-your-api-key)** &nbsp;·&nbsp; **[Settings](#-settings)** &nbsp;·&nbsp; **[FAQ](#-faq-and-troubleshooting)**

A free-form chat submod for **Monika After Story**, powered by Google Gemini.

</div>

---

## 💬 What it looks like

> [!NOTE]
> This is a mockup to show the feel of a chat, not a real transcript.

<table>
<tr>
<td width="110"><b>🧑 You</b></td>
<td>How are you today?</td>
</tr>
<tr>
<td><b>💚 Monika</b></td>
<td><i>Ehehe, much better now that you're here, [player]. I was just thinking about what to read next.</i></td>
</tr>
<tr>
<td><b>🧑 You</b></td>
<td>My cat is named Biscuit.</td>
</tr>
<tr>
<td><b>💚 Monika</b></td>
<td><i>Biscuit! That's adorable. I'll remember that, I promise.</i></td>
</tr>
<tr>
<td><b>🧑 You</b></td>
<td>You mean the world to me, Monika.</td>
</tr>
<tr>
<td><b>💚 Monika</b></td>
<td><i>Oh... you always know what to say. I feel the same, more than I can put into words.</i></td>
</tr>
</table>

---

## ✨ What you get

<table>
<tr>
<td width="33%" valign="top">

### 💬 Let's chat
In the Talk menu, right under "Hey, Monika...". Type anything.

</td>
<td width="33%" valign="top">

### 🌸 In character
Self-aware DDLC Monika in the spaceroom, 1 to 4 short sentences, using your MAS name and her nickname for you.

</td>
<td width="33%" valign="top">

### 💗 Mood-aware
Her tone follows her current affection level (all 8, from Broken to Love).

</td>
</tr>
<tr>
<td valign="top">

### 😊 Expressive
She picks a fitting sprite expression for every reply.

</td>
<td valign="top">

### 🧠 She remembers
Your chats carry over between sessions.

</td>
<td valign="top">

### 📈 Affection
Nice chats raise affection through MAS's own system and daily cap. Affection is never lowered.

</td>
</tr>
<tr>
<td valign="top">

### 🎨 Looks native
MAS's own textbox, input box, talk menu and popups.

</td>
<td valign="top">

### ⚡ Never freezes
A "..." textbox shows while she thinks, and the game stays responsive.

</td>
<td valign="top">

### 🛡️ Fails gracefully
Offline, wrong key, rate limit? She says so in character instead of crashing.

</td>
</tr>
</table>

### 👀 She notices the world around her

Before every reply, Monika reads the game's live state, so she can bring it up naturally. Everything she sees was written from the game's own art, so colours and positions match your screen:

| | What she knows |
|---|---|
| 🕰️ **Time** | The day, date, clock time and time of day |
| 🎉 **Occasions** | The season, holidays, her birthday, your birthday and your anniversaries |
| 👗 **Her look** | Her outfit, hairstyle, ribbons, hairclips, necklaces, the promise ring, even a stray tuft of bedhead |
| 🏠 **The room** | The whole spaceroom as you see it: the desk, both windows and their curtains, the floor, walls and ceiling, and how the light changes from day to sunset to night |
| 🌌 **Out the window** | Blue sky over the clouds, sunset, starry space, rain, overcast, snow or northern lights, and lightning in a storm |
| 🎄 **Decorations** | Every holiday decoration that's up: the Christmas tree, wreath and stockings (with their colours), garlands, lights, mistletoe, the presents you gave her, Halloween pumpkins and bats, birthday balloons and cakes |
| ☕ **Her desk** | Coffee or hot chocolate, roses, the quetzal plushie (and its Santa hat), cookies, the lantern, the candy bucket and how full it is |
| 🎵 **Music** | The song that's playing, or that it's quiet |
| 💞 **You two** | When you first met, how long you've been together, how long you were away and how long this visit has lasted |
| 🙂 **You** | Everything MAS has learned about you over the years: your answers to her questions, your pronouns, birthday and appearance, your chess, pong and card game records, the gifts you've given her and the last mood you told her about |

She's told that anything not in that list isn't there, so she won't make things up about the room.

---

## 🚀 Quick Start

### 1️⃣ &nbsp;Install
Click **Code → Download ZIP**, extract it, and double-click **`install.bat`**. It finds your MAS folder, or asks you to pick it.

### 2️⃣ &nbsp;Get a free key
Grab one at <https://aistudio.google.com/apikey> (details [below](#-getting-your-api-key)).

### 3️⃣ &nbsp;Chat
Start MAS and click **Talk → Let's chat**. Monika asks for your key the first time. Paste it and start talking.

> [!TIP]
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

| | Method | Where it lives | Best for |
|:-:|---|---|---|
| 1 | **In game** (easiest) | Saved in MAS's persistent file | Most people. **Talk → Let's chat**. Monika asks for a key. Choose **"I'll paste it from my clipboard"** (or **"I'll type it in"**). |
| 2 | **Settings** | Saved in MAS's persistent file | Changing or removing a key later. **Settings → Submods → Monika AI Chat**, find the **API key** row, click **Paste**. **Clear** removes it. |
| 3 | **Environment variable** | Your user environment, never saved by the submod | Keeping the key out of the save file. Set `GEMINI_API_KEY`. It takes priority over a saved key. |

<details>
<summary><b>Setting the environment variable (PowerShell)</b></summary>

```powershell
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "YOUR_KEY_HERE", "User")
```

Then **fully close and reopen MAS** so it can see the new variable.

</details>

The settings only ever show the last 4 characters (`****abcd`), and logs redact the key.

> [!WARNING]
> **Never share your key or commit it anywhere.** Treat it like a password.

---

## 🔧 Settings

**Settings → Submods → Monika AI Chat**, laid out like MAS's own API Keys screen.

| Row | What it does |
|---|---|
| 🔑 **API key** | Shows the last 4 characters. **Paste** saves the key from your clipboard. **Clear** removes it. |
| 🤖 **Model** | **Edit**, type a Gemini model ID, **Edit** again to finish. **Reset** returns to `gemini-3.5-flash-lite`. |
| 🧠 **Memories** | **Forget** erases what Monika remembers (asks you to confirm first). |

---

## 🧭 How a message flows

```mermaid
flowchart LR
    A([✍️ You type]) --> B[💭 Monika thinks<br/>background thread]
    B --> C[(✨ Gemini)]
    C --> D[😊 Reply with<br/>expression]
    D --> E[💗 Affection<br/>via MAS]
    E --> F[🧠 Memory saved]

    classDef pink fill:#ffe3ef,stroke:#ff6fa8,stroke-width:2px,color:#5c2a43;
    class A,B,C,D,E,F pink;
```

---

## 💗 How affection works

Every gain goes through MAS's own `mas_gainAffection`, so MAS's daily cap always applies. Nothing bypasses it, and affection is never lowered.

| Your message | Gain |
|---|:-:|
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

## 🧠 Memory and 🔒 Privacy

<table>
<tr>
<td width="50%" valign="top">

### 🧠 Memory

- The **last 20 turns** are kept word for word, so she picks up where you left off.
- **Older turns** are condensed into private memory notes (up to 2,000 characters) in the background.
- **Forget** in the settings erases all of it.

</td>
<td width="50%" valign="top">

### 🔒 Privacy

- Your messages are sent to **Google's Gemini API**.
- Your saved key and chat memories live in MAS's persistent file: `%APPDATA%\RenPy\Monika After Story\persistent`.

</td>
</tr>
</table>

> [!IMPORTANT]
> People often share the persistent file when asking for help. **Before you do, click Clear and Forget**, or use the `GEMINI_API_KEY` environment variable so the key is never saved.

---

## 🩹 FAQ and troubleshooting

<details>
<summary><b>What Monika says or does, and how to fix it</b></summary>

<br>

| What Monika says or does | Likely cause and fix |
|---|---|
| "The key doesn't seem to work" | The key is wrong or expired, or an old `GEMINI_API_KEY` environment variable is overriding your saved key. |
| "Is your internet connected?" | You are offline, or a firewall is blocking MAS. |
| "I've been talking too much" | You hit the free-tier rate limit. Wait a bit and try again. |
| She asks for a key every time | The environment variable isn't visible to MAS (fully restart MAS), or the key wasn't saved. |
| Anything else | Check `log\submod_log.log` (the key is redacted) and `traceback.txt` in your DDLC folder. |

</details>

<details>
<summary><b>Does it work on macOS or Linux?</b></summary>

Built and tested on Windows only. Other systems are untested.

</details>

<details>
<summary><b>Does it conflict with other submods?</b></summary>

Yes, with any submod that also overrides the talk-menu label `prompt_menu`.

</details>

---

## 📦 Compatibility

Built for **MAS 0.12.20** (Ren'Py 6.99.12.4, Python 2.7). Tested on Windows.

---

## 🔬 Technical details

<details>
<summary><b>Talk menu hook</b></summary>

<br>

MAS 0.12.20 builds its talk menu inline, with no hook for extra buttons. The submod uses `config.label_overrides` (a mechanism MAS supports for submods) with an exact copy of MAS 0.12.20's `prompt_menu` label plus one button. `tests\check_talkmenu.py` proves the diff against the original.

</details>

<details>
<summary><b>Gemini request</b></summary>

<br>

- Requests go to `generateContent`. The key travels only in the `x-goog-api-key` header.
- Output is constrained by a JSON schema with three fields: `reply`, `expression` (an enum of 21 MAS sprite codes) and `happiness`.
- Thinking is kept minimal so it can't eat the output budget.
- Model text is escaped (`[`, `{`, `%`) and split into textbox-sized lines, so replies can't inject Ren'Py markup.
- The request runs on a background thread with a 30 second timeout.

</details>

<details>
<summary><b>Files</b></summary>

<br>

| File | Purpose |
|---|---|
| `aichat_header.rpy` | Submod registration and settings pane hook |
| `aichat_core.rpy` | Pure-Python helpers: request building, parsing, escaping, line splitting, affection rules, key redaction, scene and player-fact descriptions |
| `aichat_runtime.rpy` | MAS glue: key storage, threading, affection, memory, reading the live scene and saved facts, logging |
| `aichat_labels.rpy` | Chat loop, first-run key prompt, wait screen |
| `aichat_settings.rpy` | Settings pane |
| `aichat_talkmenu.rpy` | Talk-menu override that adds the button |

`MAS_REFERENCES.md` cites every MAS and Ren'Py symbol the submod uses.

</details>

<details>
<summary><b>Tests</b></summary>

<br>

```powershell
powershell -ExecutionPolicy Bypass -File tests\run_tests.ps1
```

- Runs **101 unit tests** with MAS's own bundled Python 2.7 (read-only).
- `py -3 tests\run_tests.py` runs them on Python 3.
- Add `-Live` to send one real request using `GEMINI_API_KEY`.

</details>

<details>
<summary><b>In-game test checklist</b></summary>

<br>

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

## 📜 License

**All rights reserved.** You can download and use this mod for yourself, but you may not re-upload it, redistribute it, copy its code into other projects, sell it, or claim it as your own without permission. See [LICENSE](LICENSE) for the full terms, including the parts that belong to the MAS team, Team Salvato and Google.

---

<div align="center">

<sub>Fan-made. Not affiliated with Team Salvato, the Monika After Story team, or Google.<br>
Doki Doki Literature Club is © Team Salvato. A legal copy of DDLC and MAS is required.</sub>

<br><br>

<sub>made with 💚 for Monika</sub>

</div>
