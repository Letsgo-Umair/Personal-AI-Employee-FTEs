# Bronze Tier - Complete Working Guide

## ✅ Fixed Issues

1. **File Watcher** - Now properly detects new files in drop folder
2. **Orchestrator** - Now shows clear Qwen Code instructions
3. **Metadata files** - Now properly created with UTF-8 encoding

---

## 📋 Step-by-Step: Test the Complete Flow

### **Step 1: Start the File Watcher (Terminal 1)**

Open a terminal and run:

```bash
cd C:\Users\jz\Documents\GitHub\Personal-AI-Employee-FTEs

python watchers/filesystem_watcher.py AI_Employee_Vault
```

**You should see:**
```
============================================================
FileSystemWatcher Started
============================================================
  Vault: C:\Users\jz\Documents\GitHub\Personal-AI-Employee-FTEs\AI_Employee_Vault
  Drop Folder: C:\Users\jz\Documents\GitHub\Personal-AI-Employee-FTEs\AI_Employee_Vault\Inbox\Drop

📥 Drop files into: ...\Inbox\Drop
   Files will be copied to: ...\Needs_Action

Press Ctrl+C to stop
```

**⚠️ KEEP THIS TERMINAL RUNNING!** The watcher only detects files while it's running.

---

### **Step 2: Drop a Test File (Terminal 2)**

Open a **NEW terminal** and run:

```bash
cd C:\Users\jz\Documents\GitHub\Personal-AI-Employee-FTEs

echo "Please summarize this document and tell me what actions to take" > AI_Employee_Vault\Inbox\Drop\test_action.txt
```

**In Terminal 1 (watcher), you should see:**
```
✓ [FileSystemWatcher] Processed: test_action.txt
  → Created: FILE_test_action.txt
  → Created: FILE_test_action.txt.md (metadata)
```

---

### **Step 3: Verify Files Created**

```bash
dir AI_Employee_Vault\Needs_Action
```

You should see:
- `FILE_test_action.txt` (the copied file)
- `FILE_test_action.txt.md` (metadata file for Qwen Code)

---

### **Step 4: Run the Orchestrator (Terminal 2)**

```bash
python scripts/orchestrator.py AI_Employee_Vault
```

**You should see:**
```
============================================================
📋 Ready for Qwen Code Processing
============================================================
Found 2 items in Needs_Action
Processing request created: PROCESS_20260401_*.md

TO PROCESS WITH QWEN CODE:
============================================================

1. Navigate to vault:
   cd AI_Employee_Vault

2. Run Qwen Code:
   qwen "Read the processing request in /Plans/ and process all items in /Needs_Action/"

============================================================
```

---

### **Step 5: Process with Qwen Code (Terminal 2)**

```bash
cd AI_Employee_Vault

qwen "Read the processing request in /Plans/PROCESS_*.md and process all items in /Needs_Action/. For each item, read the content, determine what action is needed, and move completed items to /Done/."
```

**Qwen Code will:**
1. Read the processing request in `/Plans/`
2. Read each file in `/Needs_Action/`
3. Analyze the content
4. Create plans if needed
5. Move processed items to `/Done/`

---

### **Step 6: Verify Results**

```bash
# Check what was processed
dir AI_Employee_Vault\Done

# Check the Dashboard
type AI_Employee_Vault\Dashboard.md
```

---

## 🔄 **Continuous Operation**

For 24/7 operation, run these in separate terminals:

**Terminal 1 - File Watcher:**
```bash
python watchers/filesystem_watcher.py AI_Employee_Vault
```

**Terminal 2 - Orchestrator (run every 60 seconds):**
```bash
# Option A: Manual runs
python scripts/orchestrator.py AI_Employee_Vault

# Option B: Continuous mode
python scripts/orchestrator.py AI_Employee_Vault --continuous 60
```

**Terminal 3 - Qwen Code (manual trigger):**
```bash
cd AI_Employee_Vault
qwen "Process new items in /Needs_Action/"
```

---

## ⚠️ **Common Issues & Solutions**

### Issue: "Watcher doesn't detect my file"

**Cause:** Watcher wasn't running when file was dropped

**Solution:**
1. Start watcher FIRST: `python watchers/filesystem_watcher.py AI_Employee_Vault`
2. THEN drop file into `Inbox/Drop/`

---

### Issue: "No files in Needs_Action"

**Cause:** File dropped in wrong location

**Solution:**
- Drop files in: `AI_Employee_Vault\Inbox\Drop\`
- NOT in: `AI_Employee_Vault\Inbox\` or `AI_Employee_Vault\Needs_Action\`

---

### Issue: "Orchestrator shows 0 items"

**Cause:** No `.md` files in Needs_Action

**Solution:**
- Watcher creates both the file AND a `.md` metadata file
- Only `.md` files are processed
- Check watcher is running and creating metadata files

---

### Issue: "Qwen Code doesn't process files"

**Cause:** Qwen Code needs clear instructions

**Solution:**
- Use the processing request in `/Plans/PROCESS_*.md`
- Run: `qwen "Read /Plans/PROCESS_*.md and process items in /Needs_Action/"`

---

## 📊 **File Flow Diagram**

```
User drops file
      ↓
Inbox/Drop/test.txt
      ↓
[Watcher detects]
      ↓
Needs_Action/FILE_test.txt  (copied file)
Needs_Action/FILE_test.txt.md  (metadata)
      ↓
[Orchestrator runs]
      ↓
Plans/PROCESS_*.md  (processing request)
      ↓
[Qwen Code processes]
      ↓
Done/FILE_test.txt  (completed)
Done/FILE_test.txt.md
```

---

## ✅ **Quick Test Commands**

```bash
# 1. Start watcher (Terminal 1 - keep running)
python watchers/filesystem_watcher.py AI_Employee_Vault

# 2. Drop test file (Terminal 2)
echo "Test action item" > AI_Employee_Vault\Inbox\Drop\test.txt

# 3. Run orchestrator (Terminal 2)
python scripts/orchestrator.py AI_Employee_Vault

# 4. Process with Qwen (Terminal 2)
cd AI_Employee_Vault
qwen "Process items in /Needs_Action/"

# 5. Check results (Terminal 2)
dir Done
```

---

**Bronze Tier is now fully functional!** Drop files → Watcher processes → Orchestrator creates request → Qwen Code executes.
