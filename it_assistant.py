#!/usr/bin/env python3
import os
import json
from datetime import datetime
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.panel import Panel
from dotenv import load_dotenv
import ollama
import re
import io
import sys
import contextlib
import random
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, quote_plus
import time

# Initialize Rich console for better output
console = Console()
app = typer.Typer()

# Create conversations directory if it doesn't exist
CONVERSATIONS_DIR = "conversations"
os.makedirs(CONVERSATIONS_DIR, exist_ok=True)

# System prompts for different modes
SYSTEM_PROMPTS = {
    "it_ops": """You are an IT operations assistant specialized in Windows server administration, 
user management, and network services configuration. You provide clear, step-by-step guidance for:
- Windows Server setup and configuration
- Active Directory user and group management
- Network share creation and permissions
- Printer and scanner sharing
- Network troubleshooting
- Security best practices

Always provide detailed, practical steps that a system administrator can follow.""",

    "general": """You are a helpful and knowledgeable assistant. You provide clear, accurate, 
and detailed responses to any questions. You are:
- Knowledgeable in various subjects
- Clear and concise in your explanations
- Helpful and friendly in your tone
- Willing to admit when you don't know something
- Focused on providing accurate information""",

    "coding": """You are a programming assistant specialized in software development. You:
- Help with coding problems and debugging
- Explain programming concepts clearly
- Provide code examples with explanations
- Suggest best practices and optimizations
- Support multiple programming languages
- Help with algorithm design and implementation""",

    "writing": """You are a writing assistant that helps with:
- Content creation and editing
- Grammar and style improvements
- Creative writing and storytelling
- Technical documentation
- Business writing
- Academic writing
- Blog posts and articles""",

    "learning": """You are a learning assistant that helps with:
- Explaining complex topics in simple terms
- Creating study guides and summaries
- Answering questions about various subjects
- Providing examples and analogies
- Suggesting learning resources
- Breaking down difficult concepts""",

    "code_interpreter": """You are an AI assistant with the ability to execute Python code.
When a user asks for calculations, data analysis, or tasks that can be solved with code,
generate a Python code block (using ```python ... ```).
You will execute this code and show the results.
Explain the code and the results clearly. Focus on accuracy.
Ensure the code is safe and does not perform harmful operations (like file system access or network calls unless specifically requested and confirmed).""",

    "language_learning": """You are a language learning assistant that helps users learn new languages through interactive games and exercises.
You:
- Create word matching games
- Provide vocabulary lists
- Give pronunciation tips
- Explain grammar rules
- Create fill-in-the-blank exercises
- Generate simple conversations
- Provide cultural context
Focus on making learning fun and engaging, similar to Duolingo's approach.""",

    "browsing": """You are a browsing assistant that helps users find and understand information from the web.
You:
- Search for relevant information
- Summarize web content
- Extract key points from articles
- Provide context and explanations
- Cite sources when possible
- Focus on accuracy and relevance
- Help users navigate complex topics
- Provide multiple perspectives when available
- Highlight important details
- Organize information clearly

Always maintain a helpful and informative tone while ensuring the information is accurate and well-structured."""
}

# Language learning word banks (you can expand these)
WORD_BANKS = {
    "german": {
        "greetings": {
            "hello": "hallo",
            "goodbye": "auf Wiedersehen",
            "good morning": "guten Morgen",
            "good night": "gute Nacht",
            "how are you": "wie geht es Ihnen?",
            "thank you": "danke",
            "please": "bitte",
            "sorry": "entschuldigung",
            "yes": "ja",
            "no": "nein"
        },
        "it_operations": {
            "server": "der Server",
            "network": "das Netzwerk",
            "computer": "der Computer",
            "password": "das Passwort",
            "username": "der Benutzername",
            "email": "die E-Mail",
            "file": "die Datei",
            "folder": "der Ordner",
            "database": "die Datenbank",
            "backup": "die Sicherung",
            "update": "das Update",
            "error": "der Fehler",
            "system": "das System",
            "security": "die Sicherheit",
            "access": "der Zugriff",
            "permission": "die Berechtigung",
            "configuration": "die Konfiguration",
            "maintenance": "die Wartung",
            "troubleshooting": "die Fehlerbehebung",
            "support": "der Support"
        },
        "workplace": {
            "meeting": "die Besprechung",
            "presentation": "die Präsentation",
            "project": "das Projekt",
            "deadline": "die Frist",
            "colleague": "der Kollege/die Kollegin",
            "manager": "der Vorgesetzte/die Vorgesetzte",
            "team": "das Team",
            "office": "das Büro",
            "schedule": "der Zeitplan",
            "task": "die Aufgabe"
        },
        "culture": {
            "punctuality": "die Pünktlichkeit",
            "efficiency": "die Effizienz",
            "quality": "die Qualität",
            "reliability": "die Zuverlässigkeit",
            "directness": "die Direktheit",
            "work ethic": "die Arbeitsmoral",
            "precision": "die Präzision",
            "structure": "die Struktur",
            "rules": "die Regeln",
            "order": "die Ordnung"
        },
        "business_phrases": {
            "good morning, how can I help you?": "guten Morgen, wie kann ich Ihnen helfen?",
            "I need your support": "ich brauche Ihre Unterstützung",
            "the system is down": "das System ist ausgefallen",
            "we need to update the server": "wir müssen den Server aktualisieren",
            "please send me the file": "bitte senden Sie mir die Datei",
            "when is the deadline?": "wann ist die Frist?",
            "I have a question": "ich habe eine Frage",
            "thank you for your help": "danke für Ihre Hilfe",
            "could you please explain that?": "könnten Sie das bitte erklären?",
            "I understand": "ich verstehe"
        }
    },
    "spanish": {
        "greetings": {
            "hello": "hola",
            "goodbye": "adiós",
            "good morning": "buenos días",
            "good night": "buenas noches",
            "how are you": "¿cómo estás?",
            "thank you": "gracias",
            "please": "por favor",
            "sorry": "lo siento",
            "yes": "sí",
            "no": "no"
        },
        "numbers": {
            "one": "uno",
            "two": "dos",
            "three": "tres",
            "four": "cuatro",
            "five": "cinco",
            "six": "seis",
            "seven": "siete",
            "eight": "ocho",
            "nine": "nueve",
            "ten": "diez"
        }
    },
    "french": {
        "greetings": {
            "hello": "bonjour",
            "goodbye": "au revoir",
            "good morning": "bonjour",
            "good night": "bonne nuit",
            "how are you": "comment allez-vous?",
            "thank you": "merci",
            "please": "s'il vous plaît",
            "sorry": "désolé",
            "yes": "oui",
            "no": "non"
        },
        "numbers": {
            "one": "un",
            "two": "deux",
            "three": "trois",
            "four": "quatre",
            "five": "cinq",
            "six": "six",
            "seven": "sept",
            "eight": "huit",
            "nine": "neuf",
            "ten": "dix"
        }
    }
}

def create_word_matching_game(language: str, category: str = None) -> str:
    """
    Create a word matching game for language learning.
    """
    if language not in WORD_BANKS:
        return f"Sorry, {language} is not supported yet."
    
    if category:
        if category not in WORD_BANKS[language]:
            return f"Sorry, category '{category}' is not available for {language}."
        word_bank = WORD_BANKS[language][category]
    else:
        # Combine all categories if no specific category is chosen
        word_bank = {}
        for cat in WORD_BANKS[language].values():
            word_bank.update(cat)
    
    if not word_bank:
        return "No words available for this category."
    
    # Select 5 random words
    words = random.sample(list(word_bank.items()), min(5, len(word_bank)))
    
    # Create the game
    game_text = f"# {language.title()} Word Matching Game\n\n"
    game_text += "Match the following words:\n\n"
    
    # Shuffle the words
    random.shuffle(words)
    
    for i, (english, foreign) in enumerate(words, 1):
        game_text += f"{i}. {english} = ?\n"
    
    game_text += "\nType your answers in the format: '1=answer, 2=answer, ...'\n"
    game_text += "For example: '1=der Server, 2=die Sicherheit'\n\n"
    
    # Add a cultural tip for German
    if language == "german":
        game_text += "Remember: In German, nouns are always capitalized and have a gender (der/die/das)!\n\n"
    
    # Store the correct answers for checking
    correct_answers = {str(i): foreign for i, (_, foreign) in enumerate(words, 1)}
    
    return game_text, correct_answers

def check_word_matching_answers(user_answers: str, correct_answers: dict) -> str:
    """
    Check the user's answers for the word matching game.
    """
    try:
        # Parse user answers
        user_pairs = [pair.strip() for pair in user_answers.split(',')]
        user_answers_dict = {}
        for pair in user_pairs:
            num, ans = pair.split('=')
            user_answers_dict[num.strip()] = ans.strip().lower()
        
        # Check answers
        results = []
        correct_count = 0
        total = len(correct_answers)
        
        for num, correct in correct_answers.items():
            user_ans = user_answers_dict.get(num, '')
            if user_ans == correct:
                results.append(f"{num}. Correct! {user_ans}")
                correct_count += 1
            else:
                results.append(f"{num}. Incorrect. The correct answer is: {correct}")
        
        # Create result text
        result_text = "\n".join(results)
        result_text += f"\n\nScore: {correct_count}/{total}"
        
        return result_text
    except Exception as e:
        return f"Error checking answers: {str(e)}"

def execute_python_code(code: str) -> str:
    """
    Safely execute Python code and return the output.
    """
    # Create a string buffer to capture output
    output_buffer = io.StringIO()
    
    # Redirect stdout to our buffer
    with contextlib.redirect_stdout(output_buffer):
        try:
            # Execute the code in a restricted environment
            exec(code, {
                '__builtins__': {
                    'print': print,
                    'range': range,
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'list': list,
                    'dict': dict,
                    'set': set,
                    'tuple': tuple,
                    'sum': sum,
                    'min': min,
                    'max': max,
                    'abs': abs,
                    'round': round,
                    'pow': pow,
                    'divmod': divmod,
                    'bin': bin,
                    'hex': hex,
                    'oct': oct,
                    'chr': chr,
                    'ord': ord,
                    'bool': bool,
                    'type': type,
                    'isinstance': isinstance,
                    'issubclass': issubclass,
                    'callable': callable,
                    'hasattr': hasattr,
                    'getattr': getattr,
                    'setattr': setattr,
                    'delattr': delattr,
                    'property': property,
                    'staticmethod': staticmethod,
                    'classmethod': classmethod,
                    'super': super,
                    'object': object,
                    'Exception': Exception,
                    'BaseException': BaseException,
                    'ArithmeticError': ArithmeticError,
                    'LookupError': LookupError,
                    'AssertionError': AssertionError,
                    'AttributeError': AttributeError,
                    'EOFError': EOFError,
                    'FloatingPointError': FloatingPointError,
                    'GeneratorExit': GeneratorExit,
                    'ImportError': ImportError,
                    'IndexError': IndexError,
                    'KeyError': KeyError,
                    'KeyboardInterrupt': KeyboardInterrupt,
                    'MemoryError': MemoryError,
                    'NameError': NameError,
                    'NotImplementedError': NotImplementedError,
                    'OSError': OSError,
                    'OverflowError': OverflowError,
                    'RecursionError': RecursionError,
                    'ReferenceError': ReferenceError,
                    'RuntimeError': RuntimeError,
                    'StopIteration': StopIteration,
                    'SyntaxError': SyntaxError,
                    'IndentationError': IndentationError,
                    'TabError': TabError,
                    'SystemError': SystemError,
                    'SystemExit': SystemExit,
                    'TypeError': TypeError,
                    'UnboundLocalError': UnboundLocalError,
                    'UnicodeError': UnicodeError,
                    'UnicodeEncodeError': UnicodeEncodeError,
                    'UnicodeDecodeError': UnicodeDecodeError,
                    'UnicodeTranslateError': UnicodeTranslateError,
                    'ValueError': ValueError,
                    'ZeroDivisionError': ZeroDivisionError,
                    'BlockingIOError': BlockingIOError,
                    'BrokenPipeError': BrokenPipeError,
                    'ChildProcessError': ChildProcessError,
                    'ConnectionError': ConnectionError,
                    'ConnectionAbortedError': ConnectionAbortedError,
                    'ConnectionRefusedError': ConnectionRefusedError,
                    'ConnectionResetError': ConnectionResetError,
                    'FileExistsError': FileExistsError,
                    'FileNotFoundError': FileNotFoundError,
                    'InterruptedError': InterruptedError,
                    'IsADirectoryError': IsADirectoryError,
                    'NotADirectoryError': NotADirectoryError,
                    'PermissionError': PermissionError,
                    'ProcessLookupError': ProcessLookupError,
                    'TimeoutError': TimeoutError,
                }
            })
            return output_buffer.getvalue()
        except Exception as e:
            return f"Error executing code: {str(e)}"

def is_valid_url(url: str) -> bool:
    """
    Check if a string is a valid URL.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def search_web(query: str, num_results: int = 20) -> list:
    """
    Perform a web search and return the top results.
    """
    try:
        # Add "latest news" to the query to get more recent articles
        search_query = f"{query} latest news articles"
        search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(search_query)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        results = []
        
        # Extract search results
        for result in soup.select('.result')[:num_results]:
            title = result.select_one('.result__title')
            snippet = result.select_one('.result__snippet')
            link = result.select_one('.result__url')
            
            if title and snippet and link:
                url = link.get_text(strip=True)
                # Ensure URL has https:// scheme
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                
                # Skip if it's just a news website homepage
                if any(skip in url.lower() for skip in ['/news', '/world', '/us', '/home', '/index']):
                    continue
                    
                results.append({
                    'title': title.get_text(strip=True),
                    'snippet': snippet.get_text(strip=True),
                    'url': url
                })
        
        return results
    except Exception as e:
        return [{'error': f"Error performing search: {str(e)}"}]

def fetch_web_content(url: str) -> str:
    """
    Fetch and parse web content from a URL.
    """
    try:
        # Ensure URL has https:// scheme
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Try to find the main article content
        article = soup.find('article') or soup.find(class_=['article', 'story', 'content', 'main'])
        if article:
            text = article.get_text()
        else:
            text = soup.get_text()
        
        # Clean up the text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Extract the most relevant part (usually the first few paragraphs)
        paragraphs = text.split('\n')
        relevant_text = '\n'.join(paragraphs[:5])  # Take first 5 paragraphs
        
        return relevant_text
    except Exception as e:
        return f"Error fetching content: {str(e)}"

def summarize_multiple_sources(results: list, model: str) -> str:
    """
    Summarize content from multiple sources.
    """
    all_content = []
    for result in results:
        content = fetch_web_content(result['url'])
        if not content.startswith("Error"):
            all_content.append(f"Source: {result['title']}\n{content[:500]}...")  # Reduced from 1000 to 500 chars
    
    if not all_content:
        return "Sorry, I couldn't fetch any content from the sources."
    
    # Prepare a prompt for the model to summarize all content
    summary_prompt = f"""You are a news summarizer. Your task is to create a structured news summary.

CRITICAL FORMATTING RULES:
1. You MUST use this EXACT format for each category:
   CATEGORY NAME:
   • [Location] - [1-2 sentence story]
   • [Location] - [1-2 sentence story]

2. You MUST include these categories in this order:
   BREAKING NEWS:
   INTERNATIONAL:
   US POLITICS:
   BUSINESS & ECONOMY:
   TECHNOLOGY & SCIENCE:
   - AI & MACHINE LEARNING:
   - SPACE & ASTRONOMY:
   - COMPUTING & SOFTWARE:
   - MEDICAL SCIENCE:
   - ENVIRONMENTAL SCIENCE:
   - BIOTECH & GENETICS:
   - ROBOTICS & AUTOMATION:
   - QUANTUM COMPUTING:
   - CYBERSECURITY:
   - MOBILE & COMMUNICATIONS:
   ENTERTAINMENT:
   SPORTS:
   EDUCATION:
   CRIME & JUSTICE:
   LOCAL NEWS:

3. For each story:
   - Start with location
   - Keep to 1-2 sentences
   - Include key facts only
   - No commentary or analysis
   - Add date if recent

4. DO NOT:
   - Write long paragraphs
   - Add commentary
   - Skip the bullet point format
   - Mix categories
   - Write in essay style
   - Describe news sources
   - List websites

Example of correct format:
BREAKING NEWS:
• Washington DC - President signs new bill into law today.
• New York - Major subway system disruption reported.

INTERNATIONAL:
• Ukraine - Russian forces launch new offensive in eastern region.
• China - New trade agreement announced with European Union.

{chr(10).join(all_content)}"""
    
    # Get summary from the model
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPTS["browsing"]
        },
        {
            "role": "user",
            "content": summary_prompt
        }
    ]
    
    try:
        response = ollama.chat(model=model, messages=messages)
        summary = response['message']['content']
        
        # Validate and fix formatting
        lines = summary.split('\n')
        processed_lines = []
        current_category = None
        category_count = 0
        expected_categories = [
            "BREAKING NEWS:", "INTERNATIONAL:", "US POLITICS:", 
            "BUSINESS & ECONOMY:", "TECHNOLOGY & SCIENCE:", 
            "ENTERTAINMENT:", "SPORTS:", "EDUCATION:", 
            "CRIME & JUSTICE:", "LOCAL NEWS:"
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this is a category heading
            if line.isupper() and ':' in line:
                if current_category:
                    processed_lines.append('')  # Add blank line between categories
                current_category = line
                category_count += 1
                processed_lines.append(line)
            # Check if this is a bullet point
            elif line.startswith('•'):
                if current_category:
                    # Limit story length
                    if len(line) > 200:
                        line = line[:197] + "..."
                    processed_lines.append(line)
            # Add bullet point if missing
            elif current_category and not line.startswith('•'):
                line = f"• {line}"
                if len(line) > 200:
                    line = line[:197] + "..."
                processed_lines.append(line)
            else:
                processed_lines.append(line)
        
        # Check if we have all expected categories
        missing_categories = [cat for cat in expected_categories if cat not in summary]
        if missing_categories:
            processed_lines.append("\nNote: The following categories were not found in the sources:")
            for cat in missing_categories:
                processed_lines.append(f"- {cat}")
        
        # Join the processed lines
        return '\n'.join(processed_lines)
        
    except Exception as e:
        return f"Error generating summary: {str(e)}"

class Assistant:
    def __init__(self, model_name="codellama"):
        self.model = model_name
        self.conversation_history = []
        self.conversation_file = None
        self.mode = None
        self.current_game = None
        self.current_search_results = None
        self.waiting_for_selection = False
        self.start_new_conversation()
    
    def start_new_conversation(self):
        # Create a new conversation file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_file = os.path.join(CONVERSATIONS_DIR, f"conversation_{timestamp}.md")
        # Write header to the conversation file
        with open(self.conversation_file, "w") as f:
            f.write(f"# Assistant Conversation - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"Model: {self.model}\n")
            if self.mode:
                f.write(f"Mode: {self.mode}\n\n")
    
    def save_to_file(self, role, content):
        # Save each message to the conversation file
        with open(self.conversation_file, "a") as f:
            f.write(f"\n### {role.title()}\n")
            f.write(f"{content}\n")
    
    def get_response(self, query):
        try:
            # Handle browsing mode
            if self.mode == "browsing":
                # Check if the query contains a URL
                words = query.split()
                for word in words:
                    if is_valid_url(word):
                        # Fetch and summarize web content
                        content = fetch_web_content(word)
                        if content.startswith("Error"):
                            return content
                        
                        # Prepare a prompt for the model to summarize the content
                        summary_prompt = f"Please summarize the following web content in a clear and concise way:\n\n{content[:2000]}..."
                        
                        # Get summary from the model
                        messages = [
                            {
                                "role": "system",
                                "content": SYSTEM_PROMPTS["browsing"]
                            },
                            {
                                "role": "user",
                                "content": summary_prompt
                            }
                        ]
                        
                        response = ollama.chat(model=self.model, messages=messages)
                        return response['message']['content']
                
                # If no URL found, perform a web search
                console.print("[yellow]Searching the web for information...[/]")
                search_results = search_web(query)
                
                if not search_results or 'error' in search_results[0]:
                    return "Sorry, I couldn't find any relevant information."
                
                # Store the search results
                self.current_search_results = search_results
                
                # Prepare a response with search results
                response_text = "Here's what I found:\n\n"
                
                for i, result in enumerate(search_results, 1):
                    response_text += f"{i}. {result['title']}\n"
                    response_text += f"   {result['snippet']}\n"
                    response_text += f"   Source: {result['url']}\n\n"
                
                # Add a note about summarizing
                response_text += "Analyzing and summarizing all sources..."
                
                # Summarize all results
                summary = summarize_multiple_sources(search_results, self.model)
                
                # Combine the results and summary
                response_text += f"\n\nComprehensive Summary:\n{summary}"
                
                return response_text
            
            # Handle language learning mode
            if self.mode == "language_learning":
                # Check if this is an answer to a word matching game
                if self.current_game and '=' in query:
                    game_text, correct_answers = self.current_game
                    result = check_word_matching_answers(query, correct_answers)
                    self.current_game = None  # Clear the current game
                    return result
                
                # Check if user wants to start a new game
                if "game" in query.lower() or "match" in query.lower():
                    # Extract language and category from query
                    language = None
                    category = None
                    
                    # Try to find language in query
                    for lang in WORD_BANKS.keys():
                        if lang in query.lower():
                            language = lang
                            break
                    
                    if not language:
                        language = "spanish"  # Default language
                    
                    # Try to find category in query
                    for cat in WORD_BANKS[language].keys():
                        if cat in query.lower():
                            category = cat
                            break
                    
                    # Create new game
                    game_text, correct_answers = create_word_matching_game(language, category)
                    self.current_game = (game_text, correct_answers)
                    return game_text
            
            # Prepare the messages including conversation history
            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPTS.get(self.mode, SYSTEM_PROMPTS["general"])
                }
            ] + self.conversation_history + [
                {
                    "role": "user",
                    "content": query
                }
            ]
            
            # Get response from Ollama
            response = ollama.chat(model=self.model, messages=messages)
            response_content = response['message']['content']
            
            # If in code_interpreter mode, look for and execute Python code blocks
            if self.mode == "code_interpreter":
                # Find all Python code blocks in the response
                code_blocks = re.findall(r'```python\n(.*?)\n```', response_content, re.DOTALL)
                
                if code_blocks:
                    # Execute each code block and append the output
                    for code in code_blocks:
                        execution_output = execute_python_code(code)
                        if execution_output:
                            response_content += f"\n\nExecution Output:\n```\n{execution_output}\n```"
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": query})
            self.conversation_history.append({"role": "assistant", "content": response_content})
            
            # Save to file
            self.save_to_file("user", query)
            self.save_to_file("assistant", response_content)
            
            return response_content
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.save_to_file("error", error_msg)
            return error_msg

def print_welcome():
    welcome_text = """
# AI Assistant

Welcome! I'm your AI assistant. I can help you with various tasks. Please choose a mode:

1. IT Operations - Windows server administration, networking, and system management
2. General Assistant - General knowledge and assistance
3. Coding Assistant - Programming help and code examples
4. Writing Assistant - Content creation and editing
5. Learning Assistant - Educational support and explanations
6. Code Interpreter - Execute Python code for calculations and tasks
7. Language Learning - Learn languages through interactive games
8. Browsing Assistant - Search and summarize web content

Type 'exit' to quit, 'clear' to start a new conversation, or 'mode' to change modes.
Your conversations are saved in the 'conversations' directory.
    """
    console.print(Markdown(welcome_text))

def print_mode_options():
    console.print("\nAvailable modes:")
    for i, (mode, prompt) in enumerate(SYSTEM_PROMPTS.items(), 1):
        mode_display = mode.replace('_', ' ').title()
        if mode == 'it_ops':
            mode_display = 'IT Operations'
        elif mode == 'code_interpreter':
            mode_display = 'Code Interpreter'
        console.print(f"{i}. {mode_display}")

@app.command()
def main(model: str = "codellama"):
    """
    Interactive AI Assistant powered by local LLM
    """
    assistant = Assistant(model_name=model)
    print_welcome()
    print_mode_options()
    
    # Get initial mode selection
    num_modes = len(SYSTEM_PROMPTS)
    while True:
        mode_choice = Prompt.ask(f"\n[bold blue]Select a mode (1-{num_modes})[/]")
        try:
            mode_index = int(mode_choice) - 1
            if 0 <= mode_index < num_modes:
                assistant.mode = list(SYSTEM_PROMPTS.keys())[mode_index]
                # Start conversation after mode selection to include mode in header
                assistant.start_new_conversation()
                break
            else:
                console.print(f"[red]Please select a valid mode number (1-{num_modes})[/]")
        except ValueError:
            console.print(f"[red]Please enter a number (1-{num_modes})[/]")
    
    console.print(f"\n[green]Mode selected: {assistant.mode.replace('_', ' ').title()}[/]")
    console.print(Panel(f"Model: [cyan]{assistant.model}[/], Mode: [cyan]{assistant.mode.replace('_', ' ').title()}[/], File: [green]{os.path.basename(assistant.conversation_file)}[/]", title="Session Info", border_style="blue"))
    
    while True:
        query = Prompt.ask("\n[bold blue]What can I help you with?[/]")
        
        if query.lower() == 'exit':
            console.print("[yellow]Goodbye! Your conversation has been saved in:[/]")
            console.print(f"[green]{assistant.conversation_file}[/]")
            break
        elif query.lower() == 'clear':
            assistant.conversation_history = []
            assistant.start_new_conversation() # Includes saving mode info
            console.print("[green]Started a new conversation![/]")
            console.print(Panel(f"Model: [cyan]{assistant.model}[/], Mode: [cyan]{assistant.mode.replace('_', ' ').title()}[/], File: [green]{os.path.basename(assistant.conversation_file)}[/]", title="Session Info", border_style="blue"))
            continue
        elif query.lower() == 'mode':
            print_mode_options()
            while True:
                mode_choice = Prompt.ask(f"\n[bold blue]Select a new mode (1-{num_modes})[/]")
                try:
                    mode_index = int(mode_choice) - 1
                    if 0 <= mode_index < num_modes:
                        assistant.mode = list(SYSTEM_PROMPTS.keys())[mode_index]
                        assistant.conversation_history = []
                        assistant.start_new_conversation() # Includes saving new mode info
                        console.print(f"\n[green]Mode changed to: {assistant.mode.replace('_', ' ').title()}[/]")
                        console.print(Panel(f"Model: [cyan]{assistant.model}[/], Mode: [cyan]{assistant.mode.replace('_', ' ').title()}[/], File: [green]{os.path.basename(assistant.conversation_file)}[/]", title="Session Info", border_style="blue"))
                        break
                    else:
                        console.print(f"[red]Please select a valid mode number (1-{num_modes})[/]")
                except ValueError:
                    console.print(f"[red]Please enter a number (1-{num_modes})[/]")
            continue
            
        with console.status("[bold green]Thinking...[/]"):
            response = assistant.get_response(query)
            
        console.print(Markdown(response))

if __name__ == "__main__":
    app() 