import hashlib
import json
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, ForeignKey 
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
# from interview_manager import InterviewManager

Base = declarative_base()

class InterviewStep(Base):
    __tablename__ = 'interview_steps'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    # Linking this step to a specific candidate
    candidate_id = Column(Integer, ForeignKey('candidates.id'), nullable=False)
    
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    score = Column(Integer)
    difficulty = Column(String(20))
    feedback = Column(Text) # Internal technical critique
    
    # Optional: Relationship back to the candidate
    candidate = relationship("Candidate", back_populates="steps")
    
class Candidate(Base):
    __tablename__ = 'candidates'
    InterviewStep = InterviewStep
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Hashed PII (Personally Identifiable Information)
    name_hash = Column(String(64), nullable=False)
    email_hash = Column(String(64), nullable=False, unique=True)
    phone_hash = Column(String(64), nullable=False)
    
    # Professional Data (Plain Text)
    position = Column(String(100))
    experience = Column(Float)
    location = Column(String(100))
    tech_stack = Column(Text)  # We'll store the list as a JSON string
    steps = relationship("InterviewStep", order_by=InterviewStep.id, back_populates="candidate")

# Setup the SQLite engine
engine = create_engine('sqlite:///talentscout.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def anonymize(value):
    """Utility to hash sensitive strings using SHA-256."""
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()

def save_candidate_profile(data):
    """
    Saves a candidate profile while ensuring GDPR compliance through pseudonymization.
    """
    print('Received Candidate data: \n', data)
    session = Session()
    try:
        new_candidate = Candidate(
            name_hash=anonymize(data['name']),
            email_hash=anonymize(data['email']),
            phone_hash=anonymize(data['phone']),
            position=data['position'],
            experience=data['experience'],
            location=data['location'],
            tech_stack=json.dumps(data['tech_stack']) # Convert list to string
        )
        session.add(new_candidate)
        session.commit()
        print("Successfully saved anonymized candidate profile.")
    except Exception as e:
        session.rollback()
        print(f"Error saving data: {e}")
    finally:
        session.close()
    
def save_interview_turn(candidate_id, question, answer, eval_json):
    """
    Saves a single question-answer pair and its LLM evaluation.
    """
    session = Session()
    try:
        new_step = InterviewStep(
            candidate_id=candidate_id,
            question=question,
            answer=answer,
            score=eval_json.get('score'),
            difficulty=eval_json.get('difficulty'),
            feedback=eval_json.get('feedback')
        )
        session.add(new_step)
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Failed to log interview step: {e}")
    finally:
        session.close()