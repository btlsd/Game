# Game Test - Running Instructions

## Quick Start

To run the complete game flow test with automated inputs:

```bash
cd c:\Users\23btl\Programming\Game
python test_game_flow.py
```

## What the Test Does

The `test_game_flow.py` script automates the complete game flow:

1. **Starts the game** and shows the main menu
2. **Selects "1. 새로 시작 (New Game)"** automatically
3. **Goes through character creation:**
   - Character Name: "TestChar"
   - Stat Distribution: strength=10, agility=12, intelligence=8, perception=20 (Total: 50)
   - Appearance: "1" (전투형 - Combat Type)
   - Confirms character with "y" (yes)
4. **Game initialization** - Creates engine and loads all systems
5. **NPC Dialogue Sequence** - Goes through all opening dialogues:
   - Mercenary Office Introduction (4 lines)
   - First Meeting with choice (selects option 1 - Professional)
   - Attitude-based Response (Professional response)
   - Second Meeting (Professional follow-up)
   - Quest Assignment Event
   - Ending Dialogue
   - Opening Complete Event
6. **Status Display** - Shows final character stats and enzyme system

## Manual Test Instructions

If you want to run the game manually and test it yourself:

```bash
cd c:\Users\23btl\Programming\Game
python main.py
```

Then follow these steps:

### Step 1: Main Menu
```
선택하세요 (1-4): 1
```
Type `1` and press Enter to select "New Game"

### Step 2: Opening Sequence
```
[계속하려면 엔터를 누르세요...]
```
Press Enter to continue through the narrative

### Step 3: Character Creation Intro
```
[계속하려면 엔터를 누르세요...]
```
Press Enter to continue

### Step 4: Character Name
```
이름을 입력하세요: 
```
Type any name (up to 20 characters) and press Enter

Then confirm:
```
당신의 이름은 '[NAME]'입니까? (yes/no): 
```
Type `y` or `yes` and press Enter

### Step 5: Stat Distribution
```
남은 포인트: 50 / 50
────────────────────────────────────────────────────────────
strength:  0  │  힘 (STR) (근력과 신체 강인성)
agility:   0  │  민첩 (AGI) (반응속도와 손재주)
intelligence:  0  │  지능 (INT) (학습능력과 판단력)
perception:  0  │  인지 (PER) (감각과 정보 인식)
────────────────────────────────────────────────────────────

입력: 
```

Distribute 50 points with minimum 6 and maximum 20 per stat. Example:
```
strength=10 agility=12 intelligence=8 perception=20
```

**Important:** Must total exactly 50 points!

Press Enter and type `done` or `완료` to confirm:
```
입력: done
```

### Step 6: Appearance Selection
```
선택하세요 (1-4): 
```

Choose from:
- 1. 전투형 (Combat) - STR +2
- 2. 민첩형 (Agile) - AGI +2, STR -1
- 3. 지능형 (Intelligent) - INT +2, STR -1
- 4. 감각형 (Sensory) - PER +2, INT +1

Type `1` through `4` and press Enter

### Step 7: Character Confirmation
```
이 설정으로 진행하시겠습니까?
yes/no를 입력하세요: 
```

Type `y` or `yes` and press Enter

### Step 8: NPC Dialogue Sequence

You'll see 4-5 scenes of dialogue with the Mercenary Office Manager:

#### Scene 1: Introduction
```
[계속하려면 엔터를 누르세요]
```
Press Enter 4 times to go through all intro lines

#### Scene 2: First Meeting (Choice)
```
1. 나는 이 일을 위해 만들어졌다고 생각합니다.
2. 아직 뭘 해야 할지 모르겠습니다.
3. 당신이 나에게 원하는 게 뭔지 말씀해주세요.
4. 이곳에서 살아남으려면 무엇이 필요합니까?

선택: 
```

Choose 1-4 (1 = Professional, 2 = Understanding, 3 = Direct, 4 = Respect)

#### Scene 3: Attitude Response
```
[계속하려면 엔터를 누르세요]
```
Press Enter

#### Scene 4: Second Meeting
```
[계속하려면 엔터를 누르세요]
```
Press Enter twice for the two dialogue lines

#### Scene 5: Ending
```
[계속하려면 엔터를 누르세요]
```
Press Enter twice

### Step 9: Status Display

You'll see:
- Game started message
- Your character name and appearance
- Final ability stats
- Full status report
- Enzyme system status (72 hours remaining)

### Step 10: Game Entry
```
게임 진입을 위해 엔터를 누르세요...
```
Press Enter to continue

At this point, the game flow is complete and you've successfully:
✅ Created a character
✅ Gone through the opening narrative
✅ Completed the NPC dialogue sequence
✅ Initialized all game systems

## Expected Output

The test script will show:
```
════════════════════════════════════════════════════════════════════
TEST: Complete Game Flow - New Game
════════════════════════════════════════════════════════════════════
...
[All game output as above]
...
════════════════════════════════════════════════════════════════════
✓ GAME FLOW TEST COMPLETED SUCCESSFULLY
════════════════════════════════════════════════════════════════════

Test Results:
- Character creation: PASSED
- NPC dialogue sequence: PASSED
- Game initialization: PASSED
```

## Stat Distribution Examples

Here are some valid stat distributions (all total 50):

### Balanced Build
```
strength=10 agility=10 intelligence=10 perception=20
```

### Strength Focus
```
strength=20 agility=10 intelligence=6 perception=14
```

### Intelligence Focus
```
strength=6 agility=10 intelligence=20 perception=14
```

### Perception Focus
```
strength=8 agility=8 intelligence=8 perception=26
```

**Note:** Even though the max is 20 per stat, perception=26 would violate the max limit, so this example is INVALID. You must stay within 6-20 range per stat.

## Troubleshooting

### "이름을 입력해주세요" (Empty name error)
- Make sure to type a name before pressing Enter
- Name cannot be empty

### "20자 이내로 입력해주세요" (Name too long)
- Character names are limited to 20 characters maximum

### "정확히 50 포인트를 배분해야 합니다" (Wrong total)
- Double-check that all your stat values add up to exactly 50
- Example: 10 + 12 + 8 + 20 = 50 ✓

### "모든 능력치는 6~20 사이여야 합니다" (Stat out of range)
- Minimum stat value: 6
- Maximum stat value: 20
- All four stats must be in this range

## Test Verification Checklist

When running the test, verify that:

- [ ] Menu displays correctly with 4 options
- [ ] Choice "1" is registered for New Game
- [ ] Opening narrative displays the SF world description
- [ ] Character creation intro shows
- [ ] Name input accepts your character name
- [ ] Stat distribution validates total of 50 points
- [ ] Appearance menu shows 4 options with bonuses
- [ ] Character summary shows final stats with bonuses applied
- [ ] Game initializes without errors
- [ ] NPC intro dialogue displays all 4 scenes
- [ ] First meeting shows 4 dialogue choices
- [ ] Attitude-based response appears
- [ ] Second meeting dialogue plays
- [ ] Ending dialogue completes
- [ ] Status report shows correct stats
- [ ] Enzyme system shows 72 hours
- [ ] Game pauses for entry (ready for main loop)

## Files Created

- `test_game_flow.py` - Automated test script
- `GAME_FLOW_TEST_REPORT.md` - Detailed analysis of game flow
- `RUN_GAME_TEST.md` - This file with instructions

## Report Files

A detailed analysis of the complete game flow has been generated:
- `GAME_FLOW_TEST_REPORT.md` - Contains complete documentation of all screens, dialogues, and system flow

## Further Testing

For extended testing, you can:

1. Try different stat distributions
2. Try different appearance types (1-4)
3. Try different dialogue choices in the first meeting (1-4)
4. Test name validation (empty names, very long names)
5. Test stat validation (totals not 50, values out of range)

Each of these should work correctly based on the code analysis.

---

**Ready to test!** Run `python test_game_flow.py` or `python main.py` to start.
