from llm_engine import generate_response
import json, re

class InterviewManager:

    def __init__(self, candidate_data):
        if type(candidate_data['tech_stack']) == str:
            self.tech_stacks = [tech.strip() for tech in candidate_data["tech_stack"].split(",")]
            print(" got a str. tech_stacks: ", self.tech_stacks)
        elif type(candidate_data['tech_stack']) == list:
            self.tech_stacks = [tech.strip() for tech in candidate_data["tech_stack"]]
            print("  got a list. teck_stacks: ", self.tech_stacks)
        self.experience = candidate_data["experience"]

        self.current_stack_index = 0
        self.current_question_count = 0
        self.max_questions_per_stack = 3
        self.total_score = 0

        self.history = {}
        self.current_question = None
        self.phase = "ask_question"  # or "evaluate"

    def get_current_stack(self):
        if self.current_stack_index < len(self.tech_stacks):
            return self.tech_stacks[self.current_stack_index]
        return None
    
    def clean_json_string(self, text):
        # 1. Apply Colon Rule: Remove ':' if NOT preceded by '"'
        text = re.sub(r'([^"])\s*:', r'\1', text)

        # 2. Fix internal quotes in the feedback/code section
        def escape_internal_quotes(match):
            content = match.group(1)
            print(match.group(0))
            # Escape any double quotes that aren't already escaped
            escaped_content = content.replace('"', '\\"')
            return f': "{escaped_content}"'

        # This regex finds the values of keys (everything between the two outer quotes)
        # and escapes internal quotes.
        text = re.sub(r':\s*"(.*?)\"(?=\s*[,}])', escape_internal_quotes, text)
        
        return text

    def question_prompt(self, tech, experience):
        return f"""
        Generate ONE concise interview question for {tech}.

        Candidate has {experience} years of experience.

        Rules:
        - Answerable in 1-3 sentences
        - Conceptual or short scenario-based
        - Adjust Difficulty level based on experience level

        Return only the question.
        """

    def generate_question(self):
        if self.phase != 'ask_question':
            return
        print('Generating Question.')
        tech = self.get_current_stack()
        prompt = self.question_prompt(tech, self.experience)

        question = generate_response(
           """You are a technical interviewer. Generate ONE concise interview question.
           
           Rules:
            - Adjust question difficulty based on the years of Experience of the candidate. 
            - Answerable in 1-3 sentences
            - No large coding tasks
            
            Strictly return only the question. Do NOT include thought process followed, or any other extra data.
           """,
            prompt
        )

        self.current_question = question
        self.phase = "evaluate"
        return f"### {tech}\n\n{question}"

    def evaluate_answer(self, answer):
        print('Evaluating the answer.')
        system_prompt = """
            You are a Senior Technical Interviewer. Your task is to evaluate a candidate's answer and determine the complexity of the next question using adaptive testing logic.

            EVALUATION CRITERIA:
            - Accuracy: Is the technical information correct?
            - Depth: Did they explain the 'why' or just the 'what'?
            - Clarity: Is the explanation concise and professional?

            SCORING & ADAPTIVITY RULES:
            1. Score 0-4: Poor/Incorrect answer. Set difficulty to 'easy'.
            2. Score 5-7: Correct but basic or incomplete. Set difficulty to 'medium'.
            3. Score 8-10: Excellent, detailed, and accurate. Set difficulty to 'hard'.

            STRICT OUTPUT FORMAT:
            Return ONLY a JSON object with these keys:
            {
            "score": (int),
            "difficulty": "easy" | "medium" | "hard",
            "message": "Friendly but professional message to the candidate"
            "feedback": "Concise technical critique of the answer",
            }
        """

        user_prompt = f"""
            Question: {self.current_question}
            Candidate Answer: {answer}

            Evaluate the answer and provide the JSON response.
        """

        response = generate_response(system_prompt, user_prompt, max_tokens=500)
        print(response)
        tech = self.get_current_stack()
        try:
            cleaned_str = re.sub(r'^(.*)\s+```json', '', response, flags=re.DOTALL)
            json_str = re.sub(r'```(.*)', '', cleaned_str, flags=re.DOTALL)
            eval_data = self.clean_json_string(json_str)
            eval_data = json.loads(eval_data)
            current_score = eval_data['score']
            next_difficulty = eval_data['difficulty']
            
            # Update your candidate session/state
            self.total_score += current_score
            self.current_question_count += 1
            self.current_difficulty = next_difficulty
        except Exception as e:
            print(f'Error in converting str to json: {e}. response: {response}')
        

        if tech not in self.history:
            self.history[tech] = []

        self.history[tech].append({
            "question": self.current_question,
            "answer": answer,
            "evaluation": eval_data
        })

        self.current_question_count += 1

        if self.current_question_count >= self.max_questions_per_stack:
            self.current_stack_index += 1
            self.current_question_count = 0

            if self.get_current_stack() is None:
                self.phase = "completed"
                
                return eval_data['message'] + "\n\nInterview completed. Thank you!"

            self.phase = "ask_question"
            return eval_data['message'] + "\n\nMoving to next technology."

        self.phase = "ask_question"
        return eval_data['message']