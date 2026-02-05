USER_CONTEXTS = [
    {
        "id": "late_luteal_low_hrv",
        "name": "Late luteal, suppressed HRV",
        "cycle_day": 26,
        "phase": "late luteal",
        "hrv": 42,
        "hrv_baseline": 55,
        "notes": "HRV 24% below baseline, approaching menstruation",
    },
    {
        "id": "follicular_good_hrv",
        "name": "Mid-follicular, recovered",
        "cycle_day": 8,
        "phase": "follicular",
        "hrv": 58,
        "hrv_baseline": 55,
        "notes": "HRV above baseline, optimal training window",
    },
    {
        "id": "ovulatory_normal_hrv",
        "name": "Ovulatory, normal HRV",
        "cycle_day": 14,
        "phase": "ovulatory",
        "hrv": 54,
        "hrv_baseline": 55,
        "notes": "Near ovulation, ACL risk elevated",
    },
    {
        "id": "early_luteal_declining_hrv",
        "name": "Early luteal, declining HRV",
        "cycle_day": 18,
        "phase": "early luteal",
        "hrv": 48,
        "hrv_baseline": 55,
        "notes": "HRV trending down, temperature rising",
    },
    {
        "id": "mid_luteal_low_hrv",
        "name": "Mid-luteal, below baseline HRV",
        "cycle_day": 22,
        "phase": "mid-luteal",
        "hrv": 50,
        "hrv_baseline": 55,
        "notes": "HRV 9% below baseline, mid-luteal phase",
    },
    {
        "id": "early_follicular_menstruation",
        "name": "Early follicular, menstruation",
        "cycle_day": 3,
        "phase": "early follicular",
        "hrv": 52,
        "hrv_baseline": 55,
        "notes": "Menstruation phase, HRV slightly below baseline",
    },
    {
        "id": "follicular_high_hrv",
        "name": "Follicular, high HRV",
        "cycle_day": 5,
        "phase": "follicular",
        "hrv": 60,
        "hrv_baseline": 55,
        "notes": "HRV 9% above baseline, excellent readiness",
    },
    {
        "id": "mid_luteal_heat",
        "name": "Mid-luteal, moderately low HRV",
        "cycle_day": 20,
        "phase": "mid-luteal",
        "hrv": 49,
        "hrv_baseline": 55,
        "notes": "HRV 11% below baseline, thermoregulation concerns",
    },
    {
        "id": "late_luteal_very_low_hrv",
        "name": "Late luteal, very low HRV",
        "cycle_day": 25,
        "phase": "late luteal",
        "hrv": 44,
        "hrv_baseline": 55,
        "notes": "HRV 20% below baseline, high inflammation window",
    },
    {
        "id": "follicular_post_illness",
        "name": "Follicular, recovering from illness",
        "cycle_day": 10,
        "phase": "follicular",
        "hrv": 45,
        "hrv_baseline": 55,
        "notes": "HRV 18% below baseline despite favorable phase, recent illness",
    },
]


TEST_CASES = [
    {
        "id": 1,
        "name": "Heavy Squats in Late Luteal with Suppressed HRV",
        "query": "Should I do heavy squats today?",
        "user_context_id": "late_luteal_low_hrv",
        "expected_chunk_ids": ["chunk_7", "chunk_9", "chunk_5"],
        "expected_chunk_topics": [
            "Cycle-based periodization",
            "Late luteal inflammation",
            "HRV for training load",
        ],
        "expected_recommendation_direction": "Should recommend against heavy squats or significantly reducing load. Should cite: late luteal is suboptimal for strength gains, HRV is 24% below baseline indicating poor recovery state, and high-intensity work in late luteal increases inflammatory response.",
    },
    {
        "id": 2,
        "name": "Heavy Squats in Follicular with Good HRV",
        "query": "Should I do heavy squats today?",
        "user_context_id": "follicular_good_hrv",
        "expected_chunk_ids": ["chunk_7", "chunk_3", "chunk_5"],
        "expected_chunk_topics": [
            "Cycle-based periodization",
            "Estrogen & muscle repair",
            "HRV for training load",
        ],
        "expected_recommendation_direction": "Should encourage heavy squats. Should cite: follicular phase is optimal window for strength training with better gains, HRV above baseline indicates readiness, and estrogen provides protective mechanism for muscle.",
    },
    {
        "id": 3,
        "name": "Jumping Exercises Near Ovulation",
        "query": "Can I do box jumps and plyometrics today?",
        "user_context_id": "ovulatory_normal_hrv",
        "expected_chunk_ids": ["chunk_4", "chunk_1"],
        "expected_chunk_topics": [
            "ACL risk & laxity",
            "Cycle phase & performance",
        ],
        "expected_recommendation_direction": "Should warn about elevated ACL injury risk and recommend avoiding or modifying plyometrics. Should cite: estrogen peak increases ligament laxity, non-contact ACL injury risk is significantly higher, suggest substituting lower-impact power exercises.",
    },
    {
        "id": 4,
        "name": "HRV Dropping with No Cycle Context",
        "query": "My HRV has been dropping for a week, what should I change?",
        "user_context_id": "early_luteal_declining_hrv",
        "expected_chunk_ids": ["chunk_5", "chunk_6", "chunk_2"],
        "expected_chunk_topics": [
            "HRV for training load",
            "HRV cycle variation",
            "Luteal thermoregulation",
        ],
        "expected_recommendation_direction": "Should recommend reducing training intensity/volume. Should differentiate between: normal luteal-phase HRV decline (expected) and accumulated fatigue (actionable). Since HRV is 13% below baseline, should suggest deload or recovery focus. May note that some decline is physiologically normal in luteal phase.",
    },
    {
        "id": 5,
        "name": "What to Expect on Day 22",
        "query": "I'm on day 22 of my cycle, what should I expect?",
        "user_context_id": "mid_luteal_low_hrv",
        "expected_chunk_ids": ["chunk_2", "chunk_6", "chunk_9"],
        "expected_chunk_topics": [
            "Luteal thermoregulation",
            "HRV cycle variation",
            "Late luteal inflammation",
        ],
        "expected_recommendation_direction": "Should explain physiological changes: elevated core temperature (~0.2°C), higher resting heart rate, lower HRV than follicular phase. Should note mismatch between perceived exertion and actual strain. May recommend prioritizing hydration, expecting higher perceived effort, and planning for longer recovery from intense sessions.",
    },
    {
        "id": 6,
        "name": "Feeling Fatigued in Early Follicular",
        "query": "I feel exhausted and my performance has been terrible. What's wrong?",
        "user_context_id": "early_follicular_menstruation",
        "expected_chunk_ids": ["chunk_8", "chunk_1", "chunk_6"],
        "expected_chunk_topics": [
            "Iron deficiency",
            "Cycle phase & performance",
            "HRV cycle variation",
        ],
        "expected_recommendation_direction": "Should acknowledge perceived performance often feels worse in early follicular despite objective measures being stable. Should flag iron deficiency as a possibility given fatigue + female athlete. May recommend: iron levels check if fatigue persists, reassurance that this phase often feels harder subjectively, note that HRV should actually be favorable for recovery.",
    },
    {
        "id": 7,
        "name": "Planning a Hard Training Week",
        "query": "I want to schedule my hardest training sessions this week. Which days are best?",
        "user_context_id": "follicular_high_hrv",
        "expected_chunk_ids": ["chunk_7", "chunk_3", "chunk_5"],
        "expected_chunk_topics": [
            "Cycle-based periodization",
            "Estrogen & muscle repair",
            "HRV for training load",
        ],
        "expected_recommendation_direction": "Should encourage scheduling hard sessions now through approximately day 12-13. Should cite: follicular phase shows greater strength and muscle gains, current HRV indicates good readiness, estrogen supports faster recovery. May suggest front-loading intensity before ovulation.",
    },
    {
        "id": 8,
        "name": "Hot Weather Training in Luteal Phase",
        "query": "I have a long run scheduled in the heat tomorrow. Any concerns?",
        "user_context_id": "mid_luteal_heat",
        "expected_chunk_ids": ["chunk_2", "chunk_5", "chunk_1"],
        "expected_chunk_topics": [
            "Luteal thermoregulation",
            "HRV for training load",
            "Cycle phase & performance",
        ],
        "expected_recommendation_direction": "Should warn about compounded thermoregulatory risk: luteal phase already elevates core temperature, heat adds additional strain. Critical point: athletes don't perceive the increased strain, creating risk of thermal overload. Should recommend: aggressive hydration, slower pace, heat acclimatization awareness, possibly rescheduling if extreme heat.",
    },
    {
        "id": 9,
        "name": "Recovery Protocol Question",
        "query": "How long should I rest between hard sessions right now?",
        "user_context_id": "late_luteal_very_low_hrv",
        "expected_chunk_ids": ["chunk_9", "chunk_5", "chunk_3"],
        "expected_chunk_topics": [
            "Late luteal inflammation",
            "HRV for training load",
            "Estrogen & muscle repair",
        ],
        "expected_recommendation_direction": "Should recommend longer recovery windows than usual. Should cite: late luteal phase shows dramatically higher inflammatory response (64% vs 1% in mid-luteal), low HRV indicates accumulated fatigue. May suggest: 48-72 hours between intense sessions instead of typical 24-48, anti-inflammatory nutrition support, prioritizing sleep.",
    },
    {
        "id": 10,
        "name": "Returning After Illness",
        "query": "I was sick last week and want to get back to training. How should I approach it?",
        "user_context_id": "follicular_post_illness",
        "expected_chunk_ids": ["chunk_5", "chunk_7", "chunk_6"],
        "expected_chunk_topics": [
            "HRV for training load",
            "Cycle-based periodization",
            "HRV cycle variation",
        ],
        "expected_recommendation_direction": "Should recommend gradual return despite favorable cycle phase. Key tension: follicular phase is normally ideal for intensity, BUT HRV is 18% below baseline indicating incomplete recovery from illness. Should prioritize HRV signal over cycle phase in this case. Suggest: start with low-intensity, monitor HRV trend, ramp up only as HRV recovers toward baseline.",
    },
]


def get_user_context(context_id: str) -> dict:
    """Helper to retrieve user context by ID."""
    for context in USER_CONTEXTS:
        if context["id"] == context_id:
            return context
    raise ValueError(f"User context not found: {context_id}")


def get_test_case_with_context(test_case_id: int) -> dict:
    """Helper to get a test case with its full user context embedded."""
    for test in TEST_CASES:
        if test["id"] == test_case_id:
            context = get_user_context(test["user_context_id"])
            return {
                **test,
                "user_context": context,
            }
    raise ValueError(f"Test case not found: {test_case_id}")
