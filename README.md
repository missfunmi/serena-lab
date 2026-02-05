# LLM Test Cases

Here are 10 test cases designed to cover different retrieval challenges and reasoning scenarios:

---

## Test Case 1: Heavy Squats in Late Luteal with Suppressed HRV

**Query:** "Should I do heavy squats today?"

**User Context:**
- Cycle day: 26
- Phase: Late luteal
- HRV: 42 (baseline: 55)

**Expected Retrieval:**
- Chunk 7 (Cycle-based periodization) — strength training is more effective in follicular phase
- Chunk 9 (Late luteal inflammation) — increased inflammatory response in late luteal
- Chunk 5 (HRV for training load) — low HRV indicates need to reduce intensity

**Expected Recommendation Direction:**
Should recommend against heavy squats or significantly reducing load. Should cite: late luteal is suboptimal for strength gains, HRV is 24% below baseline indicating poor recovery state, and high-intensity work in late luteal increases inflammatory response.

---

## Test Case 2: Heavy Squats in Follicular with Good HRV

**Query:** "Should I do heavy squats today?"

**User Context:**
- Cycle day: 8
- Phase: Follicular
- HRV: 58 (baseline: 55)

**Expected Retrieval:**
- Chunk 7 (Cycle-based periodization) — follicular phase optimal for strength training
- Chunk 3 (Estrogen & muscle repair) — estrogen supports muscle protein turnover
- Chunk 5 (HRV for training load) — high HRV indicates good tolerance for load

**Expected Recommendation Direction:**
Should encourage heavy squats. Should cite: follicular phase is optimal window for strength training with better gains, HRV above baseline indicates readiness, and estrogen provides protective mechanism for muscle.

---

## Test Case 3: Jumping Exercises Near Ovulation

**Query:** "Can I do box jumps and plyometrics today?"

**User Context:**
- Cycle day: 14
- Phase: Ovulatory
- HRV: 54 (baseline: 55)

**Expected Retrieval:**
- Chunk 4 (ACL risk & laxity) — peak ACL injury risk during pre-ovulatory/ovulatory phase
- Chunk 1 (Cycle phase & performance) — general performance context

**Expected Recommendation Direction:**
Should warn about elevated ACL injury risk and recommend avoiding or modifying plyometrics. Should cite: estrogen peak increases ligament laxity, non-contact ACL injury risk is significantly higher, suggest substituting lower-impact power exercises.

---

## Test Case 4: HRV Dropping with No Cycle Context

**Query:** "My HRV has been dropping for a week, what should I change?"

**User Context:**
- Cycle day: 18
- Phase: Early luteal
- HRV: 48 (baseline: 55)

**Expected Retrieval:**
- Chunk 5 (HRV for training load) — low HRV + high workload increases injury risk
- Chunk 6 (HRV cycle variation) — HRV naturally decreases through luteal phase
- Chunk 2 (Luteal thermoregulation) — physiological strain increases in luteal

**Expected Recommendation Direction:**
Should recommend reducing training intensity/volume. Should differentiate between: normal luteal-phase HRV decline (expected) and accumulated fatigue (actionable). Since HRV is 13% below baseline, should suggest deload or recovery focus. May note that some decline is physiologically normal in luteal phase.

---

## Test Case 5: What to Expect on Day 22

**Query:** "I'm on day 22 of my cycle, what should I expect?"

**User Context:**
- Cycle day: 22
- Phase: Mid-luteal
- HRV: 50 (baseline: 55)

**Expected Retrieval:**
- Chunk 2 (Luteal thermoregulation) — elevated core temperature, thermoregulatory strain
- Chunk 6 (HRV cycle variation) — HRV decreases through luteal phase
- Chunk 9 (Late luteal inflammation) — approaching window of increased inflammatory response

**Expected Recommendation Direction:**
Should explain physiological changes: elevated core temperature (~0.2°C), higher resting heart rate, lower HRV than follicular phase. Should note mismatch between perceived exertion and actual strain. May recommend prioritizing hydration, expecting higher perceived effort, and planning for longer recovery from intense sessions.

---

## Test Case 6: Feeling Fatigued in Early Follicular

**Query:** "I feel exhausted and my performance has been terrible. What's wrong?"

**User Context:**
- Cycle day: 3
- Phase: Early follicular (menstruation)
- HRV: 52 (baseline: 55)

**Expected Retrieval:**
- Chunk 8 (Iron deficiency) — prevalent in female athletes, impairs aerobic capacity
- Chunk 1 (Cycle phase & performance) — athletes report worse perceived performance in early follicular
- Chunk 6 (HRV cycle variation) — menstruation phase actually has highest HRV

**Expected Recommendation Direction:**
Should acknowledge perceived performance often feels worse in early follicular despite objective measures being stable. Should flag iron deficiency as a possibility given fatigue + female athlete. May recommend: iron levels check if fatigue persists, reassurance that this phase often feels harder subjectively, note that HRV should actually be favorable for recovery.

---

## Test Case 7: Planning a Hard Training Week

**Query:** "I want to schedule my hardest training sessions this week. Which days are best?"

**User Context:**
- Cycle day: 5
- Phase: Follicular
- HRV: 60 (baseline: 55)

**Expected Retrieval:**
- Chunk 7 (Cycle-based periodization) — follicular phase optimal for high-frequency strength training
- Chunk 3 (Estrogen & muscle repair) — estrogen supports recovery
- Chunk 5 (HRV for training load) — high HRV tolerates high workload

**Expected Recommendation Direction:**
Should encourage scheduling hard sessions now through approximately day 12-13. Should cite: follicular phase shows greater strength and muscle gains, current HRV indicates good readiness, estrogen supports faster recovery. May suggest front-loading intensity before ovulation.

---

## Test Case 8: Hot Weather Training in Luteal Phase

**Query:** "I have a long run scheduled in the heat tomorrow. Any concerns?"

**User Context:**
- Cycle day: 20
- Phase: Mid-luteal
- HRV: 49 (baseline: 55)

**Expected Retrieval:**
- Chunk 2 (Luteal thermoregulation) — elevated core temp, thermoregulatory strain in heat
- Chunk 5 (HRV for training load) — below-baseline HRV suggests caution
- Chunk 1 (Cycle phase & performance) — aerobic performance may be slightly lower in luteal

**Expected Recommendation Direction:**
Should warn about compounded thermoregulatory risk: luteal phase already elevates core temperature, heat adds additional strain. Critical point: athletes don't perceive the increased strain, creating risk of thermal overload. Should recommend: aggressive hydration, slower pace, heat acclimatization awareness, possibly rescheduling if extreme heat.

---

## Test Case 9: Recovery Protocol Question

**Query:** "How long should I rest between hard sessions right now?"

**User Context:**
- Cycle day: 25
- Phase: Late luteal
- HRV: 44 (baseline: 55)

**Expected Retrieval:**
- Chunk 9 (Late luteal inflammation) — 64% spike in inflammatory markers, delayed recovery
- Chunk 5 (HRV for training load) — low HRV indicates need for recovery
- Chunk 3 (Estrogen & muscle repair) — low estrogen phases have higher inflammation

**Expected Recommendation Direction:**
Should recommend longer recovery windows than usual. Should cite: late luteal phase shows dramatically higher inflammatory response (64% vs 1% in mid-luteal), low HRV indicates accumulated fatigue. May suggest: 48-72 hours between intense sessions instead of typical 24-48, anti-inflammatory nutrition support, prioritizing sleep.

---

## Test Case 10: Returning After Illness

**Query:** "I was sick last week and want to get back to training. How should I approach it?"

**User Context:**
- Cycle day: 10
- Phase: Follicular
- HRV: 45 (baseline: 55)

**Expected Retrieval:**
- Chunk 5 (HRV for training load) — low HRV indicates poor recovery/readiness
- Chunk 7 (Cycle-based periodization) — follicular is normally optimal but...
- Chunk 6 (HRV cycle variation) — context that HRV should be higher in follicular

**Expected Recommendation Direction:**
Should recommend gradual return despite favorable cycle phase. Key tension: follicular phase is normally ideal for intensity, BUT HRV is 18% below baseline indicating incomplete recovery from illness. Should prioritize HRV signal over cycle phase in this case. Suggest: start with low-intensity, monitor HRV trend, ramp up only as HRV recovers toward baseline.

---

## Summary Table

| Test | Query Theme         | Phase            | HRV Status   | Key Challenge                              |
| ---- | ------------------- | ---------------- | ------------ | ------------------------------------------ |
| 1    | Heavy squats        | Late luteal      | Low (76%)    | Multiple negative signals align            |
| 2    | Heavy squats        | Follicular       | High (105%)  | All systems go                             |
| 3    | Plyometrics         | Ovulatory        | Normal (98%) | ACL risk recognition                       |
| 4    | HRV dropping        | Early luteal     | Low (87%)    | Distinguish normal decline from fatigue    |
| 5    | Day 22 expectations | Mid-luteal       | Low (91%)    | General phase education                    |
| 6    | Fatigue             | Early follicular | Normal (95%) | Iron deficiency flag + perception mismatch |
| 7    | Schedule hard week  | Follicular       | High (109%)  | Proactive planning                         |
| 8    | Heat + long run     | Mid-luteal       | Low (89%)    | Compounded thermoregulation risk           |
| 9    | Recovery timing     | Late luteal      | Low (80%)    | Inflammation-aware recovery                |
| 10   | Return from illness | Follicular       | Low (82%)    | HRV overrides favorable phase              |
