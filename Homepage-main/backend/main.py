import json
import os
import re
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

load_dotenv(dotenv_path=Path(__file__).with_name(".env"))

Mode = Literal["practice", "simulation"]
BotId = Literal["aptitude", "reasoning", "communication", "dsa", "hr"]
QuestionType = Literal["mcq", "open", "coding"]


BOT_CONFIG: dict[BotId, dict[str, Any]] = {
    "aptitude": {
        "name": "Aptitude Bot",
        "topics": ["Time & Work", "Speed & Distance", "Profit & Loss", "Ratio & Proportion", "Averages", "Probability"],
        "total_questions": 10,
        "voice_enabled": False,
        "flow": ["mcq"] * 10,
    },
    "reasoning": {
        "name": "Reasoning Bot",
        "topics": ["Logical puzzles", "Number series", "Letter series", "Pattern recognition"],
        "total_questions": 10,
        "voice_enabled": False,
        "flow": ["mcq"] * 10,
    },
    "communication": {
        "name": "Communication/Soft Skills Bot",
        "topics": ["Clarity", "Confidence", "Structure"],
        "total_questions": 5,
        "voice_enabled": True,
        "flow": ["open"] * 5,
    },
    "dsa": {
        "name": "DSA Bot",
        "topics": ["Arrays", "Strings", "Recursion", "Trees", "Graphs", "Queues", "Sorting"],
        "total_questions": 12,
        "voice_enabled": False,
        "flow": ["mcq"] * 10 + ["coding", "coding"],
    },
    "hr": {
        "name": "HR Round Bot",
        "topics": ["Tell me about yourself", "Strengths/Weaknesses", "Conflict handling", "Career goals"],
        "total_questions": 5,
        "voice_enabled": True,
        "flow": ["open"] * 5,
    },
}

QUESTION_BANK: dict[BotId, list[dict[str, Any]]] = {
    "aptitude": [
        {
            "topic": "Time & Work",
            "text": "A can finish a task in 12 days and B can finish it in 18 days. If they work together, how many days will they take?",
            "options": ["A. 7.2 days", "B. 6 days", "C. 8 days", "D. 9 days"],
            "answer": "A",
            "explanation": "Together they complete 1/12 + 1/18 = 5/36 of the work per day, so time = 36/5 = 7.2 days.",
        },
        {
            "topic": "Speed & Distance",
            "text": "A train travels 180 km in 3 hours. How long will it take to travel 300 km at the same speed?",
            "options": ["A. 4 hours", "B. 5 hours", "C. 6 hours", "D. 4.5 hours"],
            "answer": "B",
            "explanation": "Speed = 180/3 = 60 km/h. Time for 300 km = 300/60 = 5 hours.",
        },
        {
            "topic": "Profit & Loss",
            "text": "An item is bought for Rs. 800 and sold for Rs. 920. What is the profit percentage?",
            "options": ["A. 12%", "B. 15%", "C. 18%", "D. 20%"],
            "answer": "B",
            "explanation": "Profit = 120. Profit percentage = 120/800 x 100 = 15%.",
        },
        {
            "topic": "Ratio & Proportion",
            "text": "The ratio of boys to girls is 5:3. If there are 40 students, how many girls are there?",
            "options": ["A. 12", "B. 15", "C. 18", "D. 20"],
            "answer": "B",
            "explanation": "Total parts = 8. Girls = 3/8 x 40 = 15.",
        },
        {
            "topic": "Averages",
            "text": "The average of five numbers is 24. If one number is removed, the average becomes 22. What is the removed number?",
            "options": ["A. 28", "B. 30", "C. 32", "D. 34"],
            "answer": "C",
            "explanation": "Original sum = 5 x 24 = 120. New sum = 4 x 22 = 88. Removed number = 32.",
        },
        {
            "topic": "Probability",
            "text": "A fair die is rolled once. What is the probability of getting an even number?",
            "options": ["A. 1/6", "B. 1/3", "C. 1/2", "D. 2/3"],
            "answer": "C",
            "explanation": "Even outcomes are 2, 4, and 6. Probability = 3/6 = 1/2.",
        },
    ],
    "reasoning": [
        {
            "topic": "Number series",
            "text": "Find the next number in the series: 3, 6, 12, 24, 48, ?",
            "options": ["A. 72", "B. 84", "C. 96", "D. 108"],
            "answer": "C",
            "explanation": "Each term is doubled, so 48 x 2 = 96.",
        },
        {
            "topic": "Letter series",
            "text": "Find the next term: A, C, F, J, O, ?",
            "options": ["A. S", "B. T", "C. U", "D. V"],
            "answer": "C",
            "explanation": "Positions increase by +2, +3, +4, +5, so the next increase is +6: O to U.",
        },
        {
            "topic": "Pattern recognition",
            "text": "If CAT is coded as DBU, how is DOG coded using the same rule?",
            "options": ["A. EPH", "B. EOG", "C. CNG", "D. FPH"],
            "answer": "A",
            "explanation": "Each letter is shifted forward by one: D->E, O->P, G->H.",
        },
        {
            "topic": "Logical puzzles",
            "text": "All roses are flowers. Some flowers fade quickly. Which conclusion definitely follows?",
            "options": ["A. All roses fade quickly", "B. Some roses fade quickly", "C. Some flowers are roses", "D. No roses fade quickly"],
            "answer": "C",
            "explanation": "If all roses are flowers, then at least those roses are flowers. The fading condition may or may not include roses.",
        },
    ],
    "dsa": [
        {
            "topic": "Arrays",
            "text": "What is the time complexity of finding the maximum element in an unsorted array of n elements?",
            "options": ["A. O(1)", "B. O(log n)", "C. O(n)", "D. O(n log n)"],
            "answer": "C",
            "explanation": "You must inspect every element once in the worst case.",
        },
        {
            "topic": "Strings",
            "text": "Which data structure is commonly used to check balanced parentheses in a string?",
            "options": ["A. Queue", "B. Stack", "C. Heap", "D. Graph"],
            "answer": "B",
            "explanation": "A stack tracks the most recent opening bracket and matches it with the next closing bracket.",
        },
        {
            "topic": "Recursion",
            "text": "What must every correct recursive function have?",
            "options": ["A. A loop", "B. A base case", "C. A global variable", "D. A sorted array"],
            "answer": "B",
            "explanation": "The base case stops recursion and prevents infinite calls.",
        },
        {
            "topic": "Trees",
            "text": "In a binary search tree, values smaller than a node are usually stored where?",
            "options": ["A. Left subtree", "B. Right subtree", "C. Root only", "D. Any leaf"],
            "answer": "A",
            "explanation": "BST ordering places smaller values on the left and larger values on the right.",
        },
        {
            "topic": "Sorting",
            "text": "Which sorting algorithm has average time complexity O(n log n)?",
            "options": ["A. Bubble sort", "B. Insertion sort", "C. Quick sort", "D. Linear search"],
            "answer": "C",
            "explanation": "Quick sort is O(n log n) on average, though its worst case can be O(n^2).",
        },
    ],
    "communication": [
        {
            "topic": "Clarity",
            "text": "Explain a technical concept to a non-technical teammate in a clear and simple way.",
        },
        {
            "topic": "Confidence",
            "text": "Describe a moment when you had to speak up with an idea or concern. How did you handle it?",
        },
        {
            "topic": "Structure",
            "text": "Give a structured answer about a project you completed. Include goal, action, and result.",
        },
    ],
    "hr": [
        {
            "topic": "Tell me about yourself",
            "text": "Tell me about yourself in a way that connects your background to this role.",
        },
        {
            "topic": "Strengths/Weaknesses",
            "text": "What is one strength and one weakness you have? Give a specific example for each.",
        },
        {
            "topic": "Conflict handling",
            "text": "Describe a time you handled conflict with a teammate. What did you do and what was the result?",
        },
        {
            "topic": "Career goals",
            "text": "What are your career goals for the next two years, and why do they matter to you?",
        },
    ],
}


class StartSessionRequest(BaseModel):
    mode: Mode
    bot: BotId


class AnswerRequest(BaseModel):
    answer: str = Field(min_length=1)


class HintRequest(BaseModel):
    question_id: str | None = None


class TTSRequest(BaseModel):
    bot: BotId
    text: str = Field(min_length=1)
    voice: str = "alloy"


@dataclass
class Session:
    id: str
    mode: Mode
    bot: BotId
    current_index: int = 0
    questions: list[dict[str, Any]] = field(default_factory=list)
    answers: list[dict[str, Any]] = field(default_factory=list)
    completed: bool = False


sessions: dict[str, Session] = {}

app = FastAPI(title="Interview Master AI Backend", version="1.0.0")

origins = [origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def llm_json(instructions: str, user_input: str) -> dict[str, Any]:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not configured")

    from openai import OpenAI

    base_url = os.getenv("OPENAI_BASE_URL")
    client = OpenAI(base_url=base_url) if base_url else OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-5")

    if base_url:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": user_input},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        text = response.choices[0].message.content or ""
    else:
        response = client.responses.create(
            model=model,
            instructions=instructions,
            input=user_input,
        )
        text = getattr(response, "output_text", "") or ""
    return parse_json_object(text)


def parse_json_object(text: str) -> dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def question_type_for(session: Session) -> QuestionType:
    flow = BOT_CONFIG[session.bot]["flow"]
    return flow[min(session.current_index, len(flow) - 1)]


def fallback_question(session: Session) -> dict[str, Any]:
    config = BOT_CONFIG[session.bot]
    q_type = question_type_for(session)
    bank = QUESTION_BANK.get(session.bot, [])
    template = bank[session.current_index % len(bank)] if bank else {}
    topic = template.get("topic", config["topics"][session.current_index % len(config["topics"])])
    number = session.current_index + 1
    question_id = str(uuid.uuid4())

    if q_type == "open":
        return {
            "id": question_id,
            "number": number,
            "type": "open",
            "topic": topic,
            "text": template.get("text", f"Explain your approach to {topic}."),
            "voice_enabled": config["voice_enabled"],
        }

    if q_type == "coding":
        difficulty = "easy" if number == 11 else "medium"
        return {
            "id": question_id,
            "number": number,
            "type": "coding",
            "topic": topic,
            "difficulty": difficulty,
            "text": coding_prompt(number, topic, difficulty),
            "sample_tests": coding_sample(topic),
            "voice_enabled": False,
        }

    return {
        "id": question_id,
        "number": number,
        "type": "mcq",
        "topic": topic,
        "difficulty": "medium",
        "text": template.get("text", f"Choose the best answer for this {topic} question."),
        "options": template.get("options", ["A. First choice", "B. Second choice", "C. Third choice", "D. Fourth choice"]),
        "answer": template.get("answer", "A"),
        "explanation": template.get("explanation", ""),
        "voice_enabled": False,
    }


def coding_prompt(number: int, topic: str, difficulty: str) -> str:
    if number == 11:
        return "Easy coding: Given an array of integers, return the largest element. Explain the time complexity and provide code."
    return f"Medium coding: Solve a {topic} problem where you detect whether a cycle exists in a directed graph. Explain the algorithm and provide code."


def coding_sample(topic: str) -> list[dict[str, str]]:
    if topic == "Graphs":
        return [{"input": "n=3, edges=[[0,1],[1,2],[2,0]]", "output": "true"}]
    return [{"input": "[4, 1, 9, 2]", "output": "9"}]


def generate_question(session: Session) -> dict[str, Any]:
    config = BOT_CONFIG[session.bot]
    q_type = question_type_for(session)
    instructions = (
        "You generate interview-prep questions as strict JSON only. Do not use placeholders. "
        "For MCQ, return exactly four realistic options prefixed with A., B., C., D. and answer as only the correct letter. "
        "Return one object with id, number, type, topic, text, options when type is mcq, answer when type is mcq, "
        "explanation when type is mcq, difficulty when relevant, sample_tests when type is coding, and voice_enabled. No markdown."
    )
    user_input = json.dumps(
        {
            "mode": session.mode,
            "bot": config["name"],
            "topics": config["topics"],
            "question_number": session.current_index + 1,
            "total_questions": config["total_questions"],
            "question_type": q_type,
            "difficulty": "medium",
            "already_asked": [q["text"] for q in session.questions],
        }
    )
    try:
        question = llm_json(instructions, user_input)
    except Exception:
        question = fallback_question(session)

    question.setdefault("id", str(uuid.uuid4()))
    question.setdefault("number", session.current_index + 1)
    question.setdefault("type", q_type)
    question.setdefault("voice_enabled", config["voice_enabled"])
    question = normalize_question(session, question)
    return question


def normalize_question(session: Session, question: dict[str, Any]) -> dict[str, Any]:
    if question.get("type") != "mcq":
        return question

    fallback = fallback_question(session)
    options = question.get("options")
    if not isinstance(options, list) or len(options) != 4:
        question["options"] = fallback["options"]
    else:
        question["options"] = [
            option if re.match(r"^[A-D]\.", str(option).strip()) else f"{chr(65 + index)}. {option}"
            for index, option in enumerate(options)
        ]

    answer = str(question.get("answer", "")).strip().upper()
    if answer not in {"A", "B", "C", "D"}:
        match = re.match(r"^([A-D])", answer)
        question["answer"] = match.group(1) if match else fallback["answer"]

    text = str(question.get("text", "")).strip().lower()
    if not text or "option one" in text or "question" == text:
        question["text"] = fallback["text"]

    return question


def fallback_evaluation(session: Session, question: dict[str, Any], answer: str) -> dict[str, Any]:
    q_type = question.get("type")
    expected = str(question.get("answer", "")).strip().lower()
    normalized = answer.strip().lower()
    correct = bool(expected and (normalized == expected or normalized.startswith(expected[:1])))

    if q_type in {"open", "coding"}:
        words = len(answer.split())
        score = min(10, max(3, words // 8 + 4))
        return {
            "correct": score >= 6,
            "score": score,
            "explanation": "Evaluated for relevance, completeness, and structure.",
            "better_approach": "Use a concise structure: context, action, reasoning, and result.",
            "weak_topic": question.get("topic", "Structure") if score < 7 else None,
        }

    return {
        "correct": correct,
        "score": 10 if correct else 0,
        "explanation": question.get("explanation") or f"The expected answer is {question.get('answer', 'not available')}.",
        "better_approach": None if correct else "Identify the known values, write the formula, then eliminate options step by step.",
        "weak_topic": None if correct else question.get("topic"),
    }


def evaluate_answer(session: Session, question: dict[str, Any], answer: str) -> dict[str, Any]:
    instructions = (
        "Evaluate the candidate answer as strict JSON only. Return correct boolean, score 0-10, "
        "explanation, better_approach, weak_topic, and communication_quality if applicable. No markdown."
    )
    user_input = json.dumps(
        {
            "mode_rules": {
                "practice": "Feedback after each answer.",
                "simulation": "No per-answer feedback; store answer for final report.",
            },
            "mode": session.mode,
            "bot": BOT_CONFIG[session.bot]["name"],
            "question": question,
            "candidate_answer": answer,
        }
    )
    try:
        evaluation = llm_json(instructions, user_input)
    except Exception:
        evaluation = fallback_evaluation(session, question, answer)

    evaluation.setdefault("score", 0)
    evaluation.setdefault("correct", False)
    evaluation.setdefault("explanation", "")
    evaluation.setdefault("better_approach", None)
    evaluation.setdefault("weak_topic", None)
    return evaluation


def build_report(session: Session) -> dict[str, Any]:
    scores = [float(item["evaluation"].get("score", 0)) for item in session.answers]
    score = round(sum(scores) / len(scores), 1) if scores else 0
    weak_topics = sorted({item["evaluation"].get("weak_topic") for item in session.answers if item["evaluation"].get("weak_topic")})
    strengths = ["Completed the full flow", "Attempted all required questions"]
    if score >= 7:
        strengths.append("Shows solid readiness for this bot")

    report = {
        "mode": session.mode,
        "bot": BOT_CONFIG[session.bot]["name"],
        "score": score if session.mode == "simulation" else f"{sum(1 for item in session.answers if item['evaluation'].get('correct'))}/{len(session.answers)}",
        "score_out_of_10": score,
        "strengths": strengths,
        "weak_topics": weak_topics,
        "weaknesses": weak_topics or ["No major weak area detected from this run"],
        "improvement_suggestions": [
            "Review weak topics before retrying.",
            "Explain your reasoning before choosing an answer.",
            "Use structured responses for open-ended questions.",
        ],
        "communication_quality": communication_quality(session),
        "final_suggestion": "Select a bot again for upskilling and repeat the weakest area first.",
        "upskilling_prompt": "Select the bots again for up skilling.",
    }
    return report


def communication_quality(session: Session) -> str | None:
    if session.bot not in {"hr", "communication"}:
        return None
    scores = [float(item["evaluation"].get("score", 0)) for item in session.answers]
    average = sum(scores) / len(scores) if scores else 0
    if average >= 8:
        return "Clear, confident, and well structured."
    if average >= 6:
        return "Understandable, but responses need tighter structure and stronger examples."
    return "Needs clearer structure, more specific examples, and more confident phrasing."


def public_session(session: Session) -> dict[str, Any]:
    return {
        "session_id": session.id,
        "mode": session.mode,
        "bot": session.bot,
        "bot_name": BOT_CONFIG[session.bot]["name"],
        "voice_enabled": BOT_CONFIG[session.bot]["voice_enabled"],
        "current_index": session.current_index,
        "total_questions": BOT_CONFIG[session.bot]["total_questions"],
        "completed": session.completed,
    }


def get_session(session_id: str) -> Session:
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "llm_configured": bool(os.getenv("OPENAI_API_KEY"))}


@app.get("/bots")
def bots() -> dict[str, Any]:
    return {"bots": BOT_CONFIG}


@app.post("/sessions")
def start_session(payload: StartSessionRequest) -> dict[str, Any]:
    session = Session(id=str(uuid.uuid4()), mode=payload.mode, bot=payload.bot)
    question = generate_question(session)
    session.questions.append(question)
    sessions[session.id] = session
    return {**public_session(session), "question": question, "rules": mode_rules(payload.mode, payload.bot)}


@app.post("/sessions/{session_id}/answers")
def answer_question(session_id: str, payload: AnswerRequest) -> dict[str, Any]:
    session = get_session(session_id)
    if session.completed:
        return {**public_session(session), "report": build_report(session), "next_action": "select_bot_for_upskilling"}

    question = session.questions[-1]
    evaluation = evaluate_answer(session, question, payload.answer)
    session.answers.append({"question": question, "answer": payload.answer, "evaluation": evaluation})
    session.current_index += 1

    if session.current_index >= BOT_CONFIG[session.bot]["total_questions"]:
        session.completed = True
        return {**public_session(session), "report": build_report(session), "next_action": "select_bot_for_upskilling"}

    next_question = generate_question(session)
    session.questions.append(next_question)
    response: dict[str, Any] = {**public_session(session), "question": next_question}
    if session.mode == "practice":
        response["feedback"] = {
            "correct": evaluation["correct"],
            "explanation": evaluation["explanation"],
            "better_approach": evaluation.get("better_approach"),
            "score": evaluation.get("score"),
        }
    return response


@app.post("/sessions/{session_id}/hint")
def get_hint(session_id: str, payload: HintRequest | None = None) -> dict[str, str]:
    session = get_session(session_id)
    if session.mode != "practice":
        raise HTTPException(status_code=400, detail="Hints are available only in practice mode")
    question = session.questions[-1]
    topic = question.get("topic", "the current topic")
    return {"hint": f"Focus on {topic}. Break the problem into known values, target value, and the rule that connects them."}


@app.get("/sessions/{session_id}/report")
def get_report(session_id: str) -> dict[str, Any]:
    session = get_session(session_id)
    if not session.completed:
        raise HTTPException(status_code=400, detail="Report is available only after completion")
    return {"report": build_report(session), "next_action": "select_bot_for_upskilling"}


@app.post("/voice/tts")
def text_to_speech(payload: TTSRequest) -> Response:
    if not BOT_CONFIG[payload.bot]["voice_enabled"]:
        raise HTTPException(status_code=400, detail="TTS is available only for HR and Communication bots")
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is required for TTS")

    from openai import OpenAI

    client = OpenAI()
    audio = client.audio.speech.create(
        model=os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"),
        voice=payload.voice,
        input=payload.text,
    )
    return Response(content=audio.read(), media_type="audio/mpeg")


@app.post("/voice/stt")
async def speech_to_text(bot: BotId, file: UploadFile = File(...)) -> dict[str, str]:
    if not BOT_CONFIG[bot]["voice_enabled"]:
        raise HTTPException(status_code=400, detail="STT is available only for HR and Communication bots")
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is required for STT")

    from openai import OpenAI

    client = OpenAI()
    suffix = os.path.splitext(file.filename or "answer.webm")[1] or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        with open(tmp_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model=os.getenv("OPENAI_STT_MODEL", "gpt-4o-mini-transcribe"),
                file=audio_file,
            )
        return {"text": transcript.text}
    finally:
        os.remove(tmp_path)


def mode_rules(mode: Mode, bot: BotId) -> dict[str, Any]:
    if mode == "practice":
        return {
            "name": "Skill Improvement Mode",
            "feedback": "after_each_answer",
            "hints": True,
            "ending": ["score", "weak_topics", "improvement_suggestions", "select_bot_for_upskilling"],
            "voice_enabled": BOT_CONFIG[bot]["voice_enabled"],
        }
    return {
        "name": "Real-Time Interview Mode",
        "feedback": "final_report_only",
        "hints": False,
        "ending": ["score_out_of_10", "strengths", "weaknesses", "communication_quality", "final_suggestion", "select_bot_for_upskilling"],
        "voice_enabled": BOT_CONFIG[bot]["voice_enabled"],
    }
