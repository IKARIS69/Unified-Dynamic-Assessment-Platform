import whisper
import re
import cv2
import os

from deepface import DeepFace
from moviepy.video.io.VideoFileClip import VideoFileClip

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from django.conf import settings


# =========================================================
# LOAD MODELS ONCE
# =========================================================

model = whisper.load_model("base")

semantic_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# =========================================================
# MULTIPLE IDEAL ANSWERS
# =========================================================

IDEAL_ANSWERS = {

    # =====================================================
    # TELL ME ABOUT YOURSELF
    # =====================================================

    "Tell me about yourself.": [

        # TECH ROLES
        "I am a computer science student with experience in software development artificial intelligence and problem solving.",

        "I have worked on technical projects involving Python machine learning and web development.",

        "I am passionate about technology coding and building impactful software solutions.",

        # NON TECH ROLES
        "I am a motivated individual with strong communication teamwork and leadership skills.",

        "I enjoy working with people solving problems and contributing positively to organizations.",

        "I am hardworking adaptable and eager to continuously learn and grow professionally."
    ],


    # =====================================================
    # STRENGTHS
    # =====================================================

    "What are your strengths?": [

        # TECH
        "My strengths include problem solving logical thinking teamwork and adaptability.",

        "I learn new technologies quickly and work effectively under pressure.",

        "I have strong technical skills debugging ability and analytical thinking.",

        # NON TECH
        "My strengths are communication leadership teamwork and time management.",

        "I am highly organized responsible and capable of handling challenges calmly.",

        "I work well with teams and can adapt quickly to new environments."
    ],


    # =====================================================
    # WEAKNESSES
    # =====================================================

    "What are your weaknesses?": [

        "Sometimes I spend extra time perfecting my work but I am improving my time management.",

        "I used to hesitate while delegating tasks but I am learning to trust team members more.",

        "I can be overly detail oriented but I am balancing efficiency and quality better now.",

        "I sometimes take on too many responsibilities but I am learning prioritization skills."
    ],


    # =====================================================
    # HIRE
    # =====================================================

    "Why should we hire you?": [

        # TECH
        "You should hire me because I have strong technical skills dedication and problem solving ability.",

        "I can contribute effectively to projects through teamwork coding and fast learning.",

        "I bring technical knowledge adaptability and enthusiasm for continuous improvement.",

        # NON TECH
        "I am hardworking motivated and capable of contributing positively to the company.",

        "I have strong communication skills leadership qualities and dedication to organizational goals.",

        "I can work efficiently with teams and handle responsibilities professionally."
    ],


    # =====================================================
    # FUTURE
    # =====================================================

    "Where do you see yourself in 5 years?": [

        # TECH
        "In five years I see myself working in a senior technical role leading impactful projects.",

        "I want to grow into a software engineer or AI specialist contributing to innovative solutions.",

        "I see myself mentoring junior developers and improving my technical expertise.",

        # NON TECH
        "In five years I want to grow into a leadership role with greater responsibilities.",

        "I see myself becoming an experienced professional contributing significantly to organizational success.",

        "I aim to continuously improve my skills and take on managerial responsibilities."
    ]
}


# =========================================================
# EXPECTED KEYWORDS
# =========================================================

EXPECTED_KEYWORDS = {

    "Tell me about yourself.": [
        "student",
        "experience",
        "skills",
        "technology",
        "teamwork",
        "developer",
        "projects",
        "communication"
    ],

    "What are your strengths?": [
        "teamwork",
        "leadership",
        "adaptability",
        "problem",
        "communication",
        "technical",
        "management"
    ],

    "What are your weaknesses?": [
        "improving",
        "learning",
        "management",
        "growth",
        "development"
    ],

    "Why should we hire you?": [
        "skills",
        "team",
        "dedication",
        "contribute",
        "responsibility",
        "motivated"
    ],

    "Where do you see yourself in 5 years?": [
        "growth",
        "leadership",
        "career",
        "senior",
        "manager",
        "development"
    ]
}


# =========================================================
# BAD ANSWERS
# =========================================================

BAD_RESPONSES = [
    "idk",
    "i don't know",
    "nothing",
    "hello",
    "hi",
    "no weakness",
    "none",
    "nothing much"
]


# =========================================================
# EXTRACT AUDIO
# =========================================================

def extract_audio_from_video(video_path):

    if not os.path.exists(video_path):
        raise FileNotFoundError(
            f"Video file not found: {video_path}"
        )

    base, ext = os.path.splitext(video_path)

    if ext == "":

        new_video_path = video_path + ".webm"

        os.rename(video_path, new_video_path)

        video_path = new_video_path

    video = VideoFileClip(video_path)

    audio_filename = os.path.basename(
        video_path
    ).replace(".webm", ".wav")

    audio_path = os.path.join(
        settings.MEDIA_ROOT,
        "interview_audio",
        audio_filename
    )

    os.makedirs(
        os.path.dirname(audio_path),
        exist_ok=True
    )

    video.audio.write_audiofile(
        audio_path,
        codec="pcm_s16le"
    )

    return audio_path


# =========================================================
# SPEECH TO TEXT
# =========================================================

def convert_speech_to_text(audio_path):

    result = model.transcribe(
        audio_path,
        language="en",
        fp16=False
    )

    text = result["text"].strip()

    return text


# =========================================================
# EMOTION DETECTION
# =========================================================

def analyze_emotions(video_path):

    try:

        if not os.path.exists(video_path):
            return "neutral"

        cap = cv2.VideoCapture(video_path)

        emotions_count = {}

        frame_count = 0

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            if frame_count % 60 == 0:

                result = DeepFace.analyze(
                    frame,
                    actions=['emotion'],
                    enforce_detection=False
                )

                emotion = result[0]['dominant_emotion']

                emotions_count[emotion] = (
                    emotions_count.get(emotion, 0) + 1
                )

            frame_count += 1

        cap.release()

        if emotions_count:

            return max(
                emotions_count,
                key=emotions_count.get
            )

        return "neutral"

    except Exception as e:

        print("Emotion detection error:", e)

        return "neutral"


# =========================================================
# EMOTION SCORE
# =========================================================

def emotion_score(emotion):

    positive = [
        "happy",
        "surprise"
    ]

    neutral = [
        "neutral"
    ]

    if emotion in positive:
        return 2

    elif emotion in neutral:
        return 1

    return 0


# =========================================================
# FILLER WORDS
# =========================================================

def count_filler_words(text):

    fillers = [
        "um",
        "uh",
        "like",
        "you know",
        "actually",
        "basically",
        "so",
        "well"
    ]

    text = text.lower()

    count = 0

    for word in fillers:

        count += text.count(word)

    return count


# =========================================================
# SPEECH SPEED
# =========================================================

def speech_speed(text, duration=60):

    words = len(text.split())

    if duration == 0:
        return 0

    wpm = (words / duration) * 60

    return round(wpm, 2)


# =========================================================
# SEMANTIC SCORE
# =========================================================

def semantic_answer_score(answer, question):

    ideal_answers = IDEAL_ANSWERS.get(question)

    if not ideal_answers:
        return 5

    try:

        best_similarity = 0

        for ideal_answer in ideal_answers:

            emb1 = semantic_model.encode([answer])

            emb2 = semantic_model.encode([ideal_answer])

            similarity = cosine_similarity(
                emb1,
                emb2
            )[0][0]

            if similarity > best_similarity:

                best_similarity = similarity

        score = best_similarity * 10

        return round(score, 2)

    except Exception as e:

        print("Semantic scoring error:", e)

        return 5


# =========================================================
# KEYWORD SCORE
# =========================================================

def keyword_score(answer, question):

    keywords = EXPECTED_KEYWORDS.get(question, [])

    if not keywords:
        return 5

    answer = answer.lower()

    matched = 0

    for word in keywords:

        if word in answer:
            matched += 1

    score = (matched / len(keywords)) * 10

    return round(score, 2)


# =========================================================
# COMMUNICATION SCORE
# =========================================================

def communication_score(answer):

    words = answer.split()

    word_count = len(words)

    score = 0

    # answer length

    if word_count >= 40:
        score += 4

    elif word_count >= 20:
        score += 3

    elif word_count >= 10:
        score += 2

    else:
        score += 1

    # sentence structure

    sentences = re.split(r'[.!?]+', answer)

    sentences = [
        s for s in sentences if s.strip()
    ]

    if len(sentences) >= 3:
        score += 3

    elif len(sentences) >= 2:
        score += 2

    else:
        score += 1

    # vocabulary richness

    unique_words = len(set(words))

    if word_count > 0:

        richness = unique_words / word_count

        if richness > 0.7:
            score += 3

        elif richness > 0.5:
            score += 2

        else:
            score += 1

    return min(score, 10)


# =========================================================
# MAIN EVALUATION
# =========================================================

def evaluate_transcript(text, question):

    text_lower = text.lower().strip()

    # ==========================================
    # BAD ANSWERS PENALTY
    # ==========================================

    if text_lower in BAD_RESPONSES:
        return 1

    # ==========================================
    # INDIVIDUAL SCORES
    # ==========================================

    semantic_score = semantic_answer_score(
        text,
        question
    )

    keyword_match_score = keyword_score(
        text,
        question
    )

    communication = communication_score(text)

    fillers = count_filler_words(text)

    filler_penalty = min(
        fillers * 0.2,
        2
    )

    # ==========================================
    # FINAL HYBRID SCORE
    # ==========================================

    final_score = (

        semantic_score * 0.4 +

        keyword_match_score * 0.3 +

        communication * 0.3

    ) - filler_penalty

    final_score = max(
        min(final_score, 10),
        0
    )

    return round(final_score, 2)