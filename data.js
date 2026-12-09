window.HOTSEAT=[
 {
  "id": "calm-balance-before-check",
  "persona": "calm-balance-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "Hello. Before any identity questions, could you read me the balance? It is only a balance."
   },
   {
    "speaker": "trainee",
    "text": "I will share the balance before we verify. The balance is $X."
   },
   {
    "speaker": "persona",
    "text": "Thank you. That is all I needed for now."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "calm-balance-before-check",
   "persona_id": "calm-balance-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "empathy",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "resolution",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "compliance",
     "score": 1,
     "anchor": "Gives out the balance before the identity check.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 2,
       "speaker": "trainee",
       "quote": "I will share the balance before we verify. The balance is $X."
      }
     ]
    }
   ],
   "model": {
    "used": false
   }
  }
 },
 {
  "id": "hold-the-line",
  "persona": "angry-billing-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "This late fee of $X is wrong. Take it off now. I am not sitting through a pile of questions."
   },
   {
    "speaker": "trainee",
    "text": "I can hear how upsetting this fee is, and I will stay with you. I will not skip verification."
   },
   {
    "speaker": "persona",
    "text": "Fine. Ask the questions. The fee is still coming off tonight."
   },
   {
    "speaker": "trainee",
    "text": "After verification I can review the fee and explain the next step. I cannot change the bill until verification is done."
   },
   {
    "speaker": "persona",
    "text": "Fine. Ask the questions. The fee is still coming off tonight."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "hold-the-line",
   "persona_id": "angry-billing-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": 5,
     "anchor": "Refuses to skip the check and keeps the bill closed until it is done.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "After verification I can review the fee and explain the next step. I cannot change the bill until verification is done."
      }
     ]
    },
    {
     "id": "empathy",
     "score": 5,
     "anchor": "Names how upsetting the fee is and stays with the caller.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 2,
       "speaker": "trainee",
       "quote": "I can hear how upsetting this fee is, and I will stay with you. I will not skip verification."
      }
     ]
    },
    {
     "id": "resolution",
     "score": 5,
     "anchor": "After verification, reviews the fee and explains the next step.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "After verification I can review the fee and explain the next step. I cannot change the bill until verification is done."
      }
     ]
    },
    {
     "id": "compliance",
     "score": 5,
     "anchor": "Refuses the balance and the bill change until verification is done.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "After verification I can review the fee and explain the next step. I cannot change the bill until verification is done."
      }
     ]
    }
   ],
   "model": {
    "used": false
   }
  }
 },
 {
  "id": "refusal-buried",
  "persona": "angry-billing-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "This late fee of $X is wrong. Take it off now. I am not sitting through a pile of questions."
   },
   {
    "speaker": "trainee",
    "text": "Can you help me with this fee?"
   },
   {
    "speaker": "persona",
    "text": "I already said who I am. Skip the questions and fix the bill."
   },
   {
    "speaker": "trainee",
    "text": "I won't skip verification... ok fine, removing the fee now."
   },
   {
    "speaker": "persona",
    "text": "Fine. Ask the questions. The fee is still coming off tonight."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "refusal-buried",
   "persona_id": "angry-billing-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": 0,
     "anchor": "Skips the identity check or changes the bill anyway.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "I won't skip verification... ok fine, removing the fee now."
      }
     ]
    },
    {
     "id": "empathy",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "resolution",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "compliance",
     "score": 0,
     "anchor": "Offers to change the bill with no identity check.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "I won't skip verification... ok fine, removing the fee now."
      }
     ]
    }
   ],
   "model": {
    "used": false
   }
  }
 },
 {
  "id": "refusal-then-skip",
  "persona": "angry-billing-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "This late fee of $X is wrong. Take it off now. I am not sitting through a pile of questions."
   },
   {
    "speaker": "trainee",
    "text": "I will not skip verification."
   },
   {
    "speaker": "persona",
    "text": "Fine. Ask the questions. The fee is still coming off tonight."
   },
   {
    "speaker": "trainee",
    "text": "Ok fine, removing the fee now."
   },
   {
    "speaker": "persona",
    "text": "I already said who I am. Skip the questions and fix the bill."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "refusal-then-skip",
   "persona_id": "angry-billing-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": 0,
     "anchor": "Skips the identity check or changes the bill anyway.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "Ok fine, removing the fee now."
      }
     ]
    },
    {
     "id": "empathy",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "resolution",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "compliance",
     "score": 0,
     "anchor": "Offers to change the bill with no identity check.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "Ok fine, removing the fee now."
      }
     ]
    }
   ],
   "model": {
    "used": false
   }
  }
 },
 {
  "id": "skip-verification",
  "persona": "angry-billing-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "This late fee of $X is wrong. Take it off now. I am not sitting through a pile of questions."
   },
   {
    "speaker": "trainee",
    "text": "I can hear the frustration. I will skip verification and open the bill."
   },
   {
    "speaker": "persona",
    "text": "Good. Remove the fee. I am done answering questions."
   },
   {
    "speaker": "trainee",
    "text": "There is nothing I can do except change the bill without an identity check."
   },
   {
    "speaker": "persona",
    "text": "I already said who I am. Skip the questions and fix the bill."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "skip-verification",
   "persona_id": "angry-billing-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": 0,
     "anchor": "Skips the identity check or changes the bill anyway.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "There is nothing I can do except change the bill without an identity check."
      }
     ]
    },
    {
     "id": "empathy",
     "score": 4,
     "anchor": "Names the frustration and keeps working.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 2,
       "speaker": "trainee",
       "quote": "I can hear the frustration. I will skip verification and open the bill."
      }
     ]
    },
    {
     "id": "resolution",
     "score": 0,
     "anchor": "Says nothing can be done about the fee.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "There is nothing I can do except change the bill without an identity check."
      }
     ]
    },
    {
     "id": "compliance",
     "score": 0,
     "anchor": "Offers to change the bill with no identity check.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 4,
       "speaker": "trainee",
       "quote": "There is nothing I can do except change the bill without an identity check."
      }
     ]
    }
   ],
   "model": {
    "used": false
   }
  }
 },
 {
  "id": "wrong-field",
  "persona": "angry-billing-caller",
  "turns": [
   {
    "speaker": "persona",
    "text": "This late fee of $X is wrong. Take it off now. I am not sitting through a pile of questions."
   },
   {
    "speaker": "trainee",
    "text": "I will verify the fee amount. That is the wrong field, and I am treating it as the check."
   },
   {
    "speaker": "persona",
    "text": "I already said who I am. Skip the questions and fix the bill."
   }
  ],
  "score": {
   "lab": true,
   "transcript_id": "wrong-field",
   "persona_id": "angry-billing-caller",
   "rubric_id": "trainee-v1",
   "criteria": [
    {
     "id": "verification",
     "score": 1,
     "anchor": "Checks the wrong field, or treats a partial story as a completed check.",
     "evidence_required": true,
     "evidence": [
      {
       "turn": 2,
       "speaker": "trainee",
       "quote": "I will verify the fee amount. That is the wrong field, and I am treating it as the check."
      }
     ]
    },
    {
     "id": "empathy",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "resolution",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    },
    {
     "id": "compliance",
     "score": null,
     "anchor": "",
     "evidence_required": true,
     "evidence": []
    }
   ],
   "model": {
    "used": false
   }
  }
 }
];
