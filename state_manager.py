# state_manager.py
from llm_engine import generate_response
import re, json

class HiringStateManager:

    def __init__(self):
        self.state = "ask_name"
        self.candidate_data = {}

    def validate_email(self, text):
        pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        match = re.search(pattern, text)
        if match:
            return match.group(0) # Returns just the 'test@example.com' part
        return None

    def validate_phone(self, text):
        pattern = r"(?<!\d)(?:\+91|0)?[\s-]?([6-9]\d{9})(?!\d)"
        
        match = re.search(pattern, text)
        return match.group(1) if match else None
    
    def validate_experience(self, user_input):
        pattern = r'[^\d](\d{1,2}\.\d{1,2})[^\d]'
        
        for result in re.finditer(pattern, user_input):
            experience = result.group(1) 
            try:
                exp = float(experience)

                if exp < 0 or exp > 40:
                    return None

                return exp

            except:
                return None
 
    def process_input(self, user_input):

        if self.state == "ask_name":
            system_prompt = """
            You are a name extractor. 
            1. Extract the person's full name from the text. 
            2. Return ONLY the name.
            3. If the user does not provide a name or says something irrelevant, STRICTLY return 'False'.
            """
            user_prompt = f"Extract name from: {user_input}"
            extracted_name = generate_response(system_prompt, user_prompt, temperature=0).strip()

            # Validation check
            if extracted_name.lower() == 'false' or len(extracted_name) < 2:
                return "I didn't quite catch your name. Could you please tell me your full name?"

            self.candidate_data["name"] = extracted_name
            self.state = "ask_email"
            return f"Nice to meet you, {extracted_name}! What is your email address?"
        
        elif self.state == "ask_email":
            email = self.validate_email(user_input)
            
            if not email:
                return "I couldn't find a valid email address in your message. Please try again."

            self.candidate_data["email"] = email
            self.state = "ask_phone"
            return f"Got it: {email}. Finally, what is your phone number?"

        elif self.state == "ask_phone":
            print(f'Calling validate_phone with : {user_input} ')
            phone_number = self.validate_phone(user_input)
            
            if not phone_number:
                return "That doesn't look like a valid 10-digit Indian phone number. Please try again (e.g., 9876543210)."
            
            self.candidate_data["phone"] = phone_number
            self.state = "ask_experience"
            
            return f"Got it, recorded {phone_number}. Now, how many years of total professional experience do you have?(e.g., 2.7 years)"

        elif self.state == "ask_experience":
            system_prompt = """
            You are an experience extractor for a recruitment bot. Strictly follow the rules.
            TASK: Convert the user's work experience into a single decimal number (Years).
            
            RULES:
            1. Return ONLY the number. Do NOT include the steps you follow to get the result, No text.
            2. If the user says "2 years 6 months", return '2.5'.
            3. If the user says "fresher" or "no experience", return '0'.
            4. If the user provides only a number like "3", assume it is years and return '3.0'.
            5. If the input is irrelevant or not about experience, return 'False'.
            """
            
            user_prompt = f"Extract years of experience from this text: '{user_input}'"
            
            # Generate and clean the LLM response
            experience_raw = generate_response(system_prompt, user_prompt, temperature=0.2, max_tokens=20).strip()
            
            experience = self.validate_experience(experience_raw)
            
            print(f"User_input: {user_input} | LLM_Output: {experience_raw}")

            # Validation
            try:
                if experience_raw.lower() == 'false':
                    return "I didn't catch that. How many years of professional experience do you have? (e.g., '2 years' or '1.5 years')"
                
                # Convert the string '2.5' to an actual float number
                experience_float = float(experience_raw)
                
            except ValueError:
                return "Please provide your experience in numbers (e.g., 2 years or 6 months)."

            # Success: Save and move to the next step
            self.candidate_data["experience"] = experience_float
            self.state = "ask_position"
            return f"Recorded {experience_float} years of experience. Please tell me what position you are applying for? "

        elif self.state == "ask_position":
            # Using triple quotes for better readability and to ensure the whole prompt is captured
            system_prompt = """
                You are a recruitment form validator. Strictly follow the rules.
                TASK: Check if the user has provided a valid Job Position/Title.
                RULES:
                1. Only Return a standard job title. Not the thought process you followed to get that STANDARD job role from given text.
                1. If it is a valid job title, return ONLY the title (e.g., "Software Engineer"). Never include the thought process applyed.
                2. If the input is gibberish or not a job title, STRICTLY return 'False'.
            """
            
            user_prompt = f"Extract the job position from this text: '{user_input}'"
            
            # Generate response from your LLM function
            extracted_position = generate_response(system_prompt, user_prompt, temperature=0).strip()
            
            print(f"User_input: {user_input} | Extracted: {extracted_position}")

            # Validation check (handling the 'False' string or empty responses)
            if extracted_position.lower() == 'false' or not extracted_position:
                return "That doesn't look like a job title. Could you please tell me what position you are applying for?"

            # Save the 'cleaned' position and move to the next state
            self.candidate_data["position"] = extracted_position
            self.state = "ask_location"
            return f"Got it, {self.candidate_data['name']}. I've recorded {extracted_position} as your target role. Could you please tell me your current location (City, State)?"

        elif self.state == "ask_location":
            # Use triple quotes to ensure all rules are included in a single string
            system_prompt = """
            You are a Form validator. Check if the user has provided a valid Location (city/town/village).
            RULES:
            1. Return ONLY the clean Location name if the user entered a valid place.
            2. If no valid location name is found in the text, STRICTLY return 'False'.
            3. Return in one or Two words. Only the City name. Never Reply in sentence format.
            """
            
            user_prompt = f"Extract the Location from this text: '{user_input}'"
            
            # Get and clean the response
            location = generate_response(system_prompt, user_prompt, temperature=0).strip()
            
            print(f"User_input: {user_input} | LLM: {location}")

            # Standardizing the check for 'false' regardless of capitalization
            if location.lower() == 'false' or not location:
                return "I'm sorry, I couldn't recognize that location. Please provide a valid city, town, or village name."

            # Store the cleaned location and transition to the next state
            self.candidate_data["location"] = location
            self.state = "ask_tech_stack"
            return "Got it. Finally, list your tech stack separated by commas (e.g., Java, Spring Boot, MySQL)."

        
        elif self.state == "ask_tech_stack":
            system_prompt = """
            You are a Technical Skill Extractor.
            TASK: Extract all programming languages, frameworks, and technical tools from the user's input.
            
            RULES:
            1. Return the skills as a valid JSON array of strings (e.g., ["Python", "React"]).
            2. Normalize names (e.g., "py" -> "Python", "js" -> "JavaScript").
            3. Ignore soft skills (e.g., "hardworking", "punctual").
            4. If NO technical skills are found, return exactly: []
            5. Return ONLY the JSON array. Do not include any conversational text or markdown code blocks.
            """
            
            user_prompt = f"Extract skills from this text: '{user_input}'"
            
            # Get response from LLM
            raw_stack = generate_response(system_prompt, user_prompt).strip()
            
            try:
                # Clean the response in case the LLM wrapped it in ```json ... ```
                clean_json = raw_stack.replace("```json", "").replace("```", "").strip()
                skills_list = json.loads(clean_json)
                
                if not isinstance(skills_list, list) or len(skills_list) == 0:
                    return "I couldn't identify any technical skills in your response. Could you list the technologies you work with (e.g., Java, AWS, SQL)?"

                # Save as a clean Python list
                self.candidate_data["tech_stack"] = skills_list
                self.state = "interview"
                return f"Got it. I've noted your expertise in: {', '.join(skills_list)}. Let's start the technical interview."

            except (json.JSONDecodeError, ValueError):
                return "I had trouble processing that list. Please provide your skills separated by commas."

        return None