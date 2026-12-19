# Grandcare Reminder: medication reminders for Grandpa via Telegram

> A small Python bot that helps a family share the care of an elderly relative: it reminds everyone when it is time for medicine, injections or health checks, records who did it, and warns when a health reading is outside the doctor's limits.

**Author:** Nguyen Quang Minh · **Class:** 12AL1 · **School:** Nguyen Sieu School · **Date:** June–August 2026, during an internship at Aritech

## Why I built this

My grandfather is elderly, has several long-term health conditions and is currently bedridden. Our whole family (my parents, aunts and uncles) takes turns looking after him.

He takes several medicines and needs injections at fixed times. His doctor also asked us to check his blood pressure every morning, his blood sugar before the evening injection, and his SpO2 when needed. When many people share the care and shifts change often, two things can easily happen. A dose gets missed, because everyone thinks the previous person already gave it. Or a dose is given twice, because the next person doesn't know the previous one already did. Either mistake can be dangerous for him.

So I wrote this program. At each scheduled time it posts a reminder to the family's Telegram group. Whoever finishes the task types "xong" ("done"), and everyone can see who did it and when. After measuring blood pressure, blood sugar or SpO2, the person types the result into the group; the program records it and warns if it is outside the doctor's limits. If nobody answers, the program reminds once more. At the end of the week there is a report showing which rounds were not confirmed and all the readings, which we can bring to doctor's appointments.

I tried to keep the code very simple, so that someone just starting to learn Python can read and understand it.

> Note: the bot's messages and the commands typed in the group are in Vietnamese, because my family uses Vietnamese. Variable names in the code are Vietnamese without accents.

## Screenshots

_(Add screenshots here.)_

- A reminder message in the Telegram group
- A health reading with a warning
- Output of `python bao_cao.py mau 2026-11-06`

## Results from real use

_(Add after using it with the family: how long it has run, how many rounds were confirmed, feedback from family members.)_

## What it does

The Python program runs on a laptop at Grandpa's home. When it is time for medicine, an injection or a health check, it posts a message to the family Telegram group. Family members type `xong` in the group when they are done. The program records who confirmed and when, and sends one more reminder if nobody has answered yet.

## Setup

1. Install Python 3.10 or newer, then install the library: `pip install requests`
2. Create a bot: in Telegram, message `@BotFather`, type `/newbot`, follow the instructions and save the **token**.
3. **Turn off the bot's privacy mode**: in BotFather type `/mybots` → choose the bot → Bot Settings → Group Privacy → Turn off. Otherwise the bot cannot read the "xong" messages family members type in the group.
4. Create the family group, add the bot to it, and send a few messages in the group.
5. Get the `CHAT_ID`: open `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser and find `"chat":{"id":-...}`. A group ID is a negative number.
6. Copy `cau_hinh_mau.py` to `cau_hinh.py` and fill in:
   - `TOKEN` and `CHAT_ID` from the steps above. **Never share this file.**
   - `LICH_THUOC`: each time and the tasks for that time (medicine, injection, health check), exactly as prescribed by the doctor. Times must be written as `HH:MM` (e.g. `08:00`, not `8:00`). Tasks at the same time are grouped into one reminder and need only one `xong`.
   - `NGUONG`: warning limits for blood pressure, blood sugar and SpO2. **Fill them in exactly as the doctor advises.** If a value is `None`, the program does not warn on that side.
   - Optionally adjust `PHUT_NHAC_LAI` (minutes before re-reminding), `PHUT_CHOT_SO` (minutes before closing a round), `GIAY_KIEM_TRA` (seconds between checks).

## Running

```
python nhac_thuoc.py
```

Test run that sends nothing to Telegram (only prints messages on screen):

```
python nhac_thuoc.py --thu
```

Press Ctrl+C to stop. Each round is written to `nhat_ky.csv` when someone confirms it, or when `PHUT_CHOT_SO` minutes pass with no confirmation (then the bot also tells the group). If someone types `xong` when no round is waiting, the bot replies so they know.

## Recording health readings

After measuring, type into the group using this format (not case-sensitive):

| Reading | Type | Notes |
|---|---|---|
| Blood pressure ("huyết áp") | `ha 135/80` | systolic / diastolic, mmHg |
| Blood sugar ("đường huyết") | `dh 6.5` or `dh 6,5` | mmol/L |
| SpO2 | `spo2 92` | % |

The program saves the reading to `chi_so.csv` and replies in the group. If it is outside the limits in `NGUONG`, the reply includes a **CẢNH BÁO** (WARNING) line. If the format is wrong, the bot shows how to type it.

Note: if the blood sugar meter shows mg/dL (for example 126), the program will not accept it. Switch the meter to mmol/L or change the code.

## Weekly report

```
python bao_cao.py
```

Prints a report for the 7 days ending today (including today): confirmation rate, rounds nobody confirmed, and all blood pressure, blood sugar and SpO2 readings.

Try it with the sample files: `python bao_cao.py mau 2026-11-06`

## Testing

```
python kiem_thu.py
```

The tests do not need `cau_hinh.py`, do not use the network, and do not write to the real `nhat_ky.csv` or `chi_so.csv`. The functions in `tien_ich.py` and `bao_cao.py` are tested with three kinds of data: normal, boundary and invalid.

| Function | Data type | Test data | Expected result |
|---|---|---|---|
| `gio_hop_le` (valid time) | Normal | `"08:00"`, `"19:30"` | True |
| | Boundary | `"00:00"`, `"23:59"` | True |
| | Boundary | `"24:00"`, `"12:60"` | False |
| | Invalid | `"8:00"`, `"08-00"`, `"ab:cd"`, `""` | False |
| `den_gio_nhac` (due at 08:00, close after 20 min) | Boundary | 07:59 | Not yet |
| | Boundary | 08:00 | Remind |
| | Normal | 08:10 | Remind |
| | Boundary | 08:19 | Remind |
| | Boundary | 08:20 | No longer remind |
| `la_tin_xong` (is "done" message) | Normal | `"xong"`, `"Xong"` | True |
| | Boundary | `" XONG "` | True |
| | Invalid | `"ok"`, `"xong rồi"`, `""` | False |
| `chon_luot_cho_lau_nhat` (oldest waiting round) | Boundary | No rounds waiting | `None` |
| | Normal | Rounds 08:00 and 20:00 | `"08:00"` (reminded earlier) |
| `tinh_phan_tram` (percentage) | Normal | 8 of 10 | 80 |
| | Boundary | 2 of 3 | 67 (rounded up) |
| | Invalid | 0 of 0 | 0 (no division by zero) |
| `doc_chi_so` (read a health reading) | Normal | `"ha 135/80"`, `"dh 6.5"`, `"dh 6,5"`, `"spo2 92"` | Read correctly |
| | Boundary | `"spo2 100"`, `"dh 1"` | Read correctly |
| | Boundary | `"spo2 101"`, `"dh 0.5"` | Rejected |
| | Invalid | `"ha 135"`, `"ha 80/135"`, `"dh 126"` (mg/dL), `"dh abc"` | Rejected |
| `kiem_tra_nguong` (check limits; blood sugar 4–15) | Normal | 6.5 | No warning |
| | Boundary | 4 | No warning |
| | Boundary | 3.9 | Low warning |
| | Invalid | Limits not set (`None`) | No warning |
| `tao_bao_cao` (weekly report) | Normal | `nhat_ky_mau.csv`, up to 2026-11-06 | 10 rounds, 8 confirmed (80%) |
| | Boundary | Date range with no data | 0 rounds |
| | Invalid | File does not exist | "chưa có lượt thuốc nào" (no rounds yet) |
| `tao_bao_cao_chi_so` (readings report) | Normal | `chi_so_mau.csv`, up to 2026-11-06 | 5 blood pressure, 5 blood sugar, 1 SpO2 |
| | Invalid | File does not exist | "chưa có lần đo nào" (no readings yet) |

The parts that need real Telegram (sending messages, reading "xong", re-reminding, closing rounds) are tested by hand; see below.

## Not yet verified (needs real-world testing)

- Whether the bot can read "xong" messages in the group (depends on turning off privacy mode above).
- Re-reminding after 10 minutes and closing after 20 minutes with real Telegram; running for a full day past midnight.

## Known limitations

- If the program is restarted within 20 minutes after a reminder, the reminder for an unclosed round may be sent again. This is an accepted limitation.
- If the laptop is off or asleep for longer than `PHUT_CHOT_SO` minutes after a scheduled time, that round will not be reminded or recorded. Turn off sleep mode on the laptop.
- `cau_hinh.py`, `nhat_ky.csv` and `chi_so.csv` hold real data and are listed in `.gitignore`.
- Health warnings are only reminders for the family and do not replace the doctor's advice.

## Files

| File | Purpose |
|---|---|
| `nhac_thuoc.py` | Main program: reminds on schedule, receives "xong", records the log and health readings |
| `tien_ich.py` | Small helper functions with no network or file access, easy to test |
| `bao_cao.py` | Prints the 7-day report from the log |
| `kiem_thu.py` | Tests for the functions in `tien_ich.py` and `bao_cao.py` |
| `cau_hinh_mau.py` | Sample configuration, schedule and warning limits; copy to `cau_hinh.py` |
| `nhat_ky_mau.csv`, `chi_so_mau.csv` | Sample data for trying the report |

## License

MIT License. _(Choose "MIT License" when creating the repository on GitHub.)_
