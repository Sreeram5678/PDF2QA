import streamlit as st
from typing import List, Dict, Optional, Any
import json
import re
from dataclasses import dataclass
from enum import Enum


class QuestionType(Enum):
    """Enumeration of supported question types"""
    MULTIPLE_CHOICE = "Multiple Choice"
    TRUE_FALSE = "True/False"
    SHORT_ANSWER = "Short Answer"
    FILL_BLANK = "Fill in the Blank"
    MATCHING = "Matching"
    ESSAY = "Essay"
    NUMERICAL = "Numerical"
    CODE_SNIPPET = "Code Snippet"
    DIAGRAM_LABELING = "Diagram Labeling"
    CASE_STUDY = "Case Study"


class DifficultyLevel(Enum):
    """Enumeration of difficulty levels"""
    BEGINNER = "Beginner"
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"
    EXPERT = "Expert"


@dataclass
class QuestionTemplate:
    """Data class for question templates"""
    name: str
    description: str
    question_type: QuestionType
    difficulty: DifficultyLevel
    template: str
    variables: List[str]
    example: str
    tags: List[str]


class QuestionCustomizer:
    """Advanced question customization and template management"""
    
    def __init__(self):
        self.templates = self._load_default_templates()
        self.custom_settings = {}
    
    def _load_default_templates(self) -> Dict[str, QuestionTemplate]:
        """Load default question templates"""
        templates = {}
        
        # Multiple Choice Templates
        templates["mc_basic"] = QuestionTemplate(
            name="Basic Multiple Choice",
            description="Standard multiple choice with 4 options",
            question_type=QuestionType.MULTIPLE_CHOICE,
            difficulty=DifficultyLevel.MEDIUM,
            template="What is the correct answer to: {question_text}?\nA) {option_a}\nB) {option_b}\nC) {option_c}\nD) {option_d}",
            variables=["question_text", "option_a", "option_b", "option_c", "option_d"],
            example="What is the capital of France?\nA) London\nB) Paris\nC) Berlin\nD) Madrid",
            tags=["basic", "multiple-choice", "standard"]
        )
        
        templates["mc_advanced"] = QuestionTemplate(
            name="Advanced Multiple Choice",
            description="Multiple choice with explanation requirement",
            question_type=QuestionType.MULTIPLE_CHOICE,
            difficulty=DifficultyLevel.HARD,
            template="Which of the following is correct regarding {topic}? Select the best answer and explain why.\nA) {option_a}\nB) {option_b}\nC) {option_c}\nD) {option_d}",
            variables=["topic", "option_a", "option_b", "option_c", "option_d"],
            example="Which of the following is correct regarding machine learning? Select the best answer and explain why.\nA) All ML models require labeled data\nB) Deep learning is always better than traditional ML\nC) Overfitting occurs when model performs well on training data but poorly on test data\nD) Feature engineering is not important for deep learning",
            tags=["advanced", "multiple-choice", "explanation"]
        )
        
        # True/False Templates
        templates["tf_basic"] = QuestionTemplate(
            name="Basic True/False",
            description="Simple true/false statement",
            question_type=QuestionType.TRUE_FALSE,
            difficulty=DifficultyLevel.EASY,
            template="True or False: {statement}",
            variables=["statement"],
            example="True or False: The Earth is the third planet from the Sun.",
            tags=["basic", "true-false", "simple"]
        )
        
        templates["tf_justification"] = QuestionTemplate(
            name="True/False with Justification",
            description="True/false with explanation requirement",
            question_type=QuestionType.TRUE_FALSE,
            difficulty=DifficultyLevel.MEDIUM,
            template="True or False: {statement}\nIf false, explain why:",
            variables=["statement"],
            example="True or False: All programming languages are compiled.\nIf false, explain why:",
            tags=["true-false", "justification", "explanation"]
        )
        
        # Short Answer Templates
        templates["sa_basic"] = QuestionTemplate(
            name="Basic Short Answer",
            description="Simple short answer question",
            question_type=QuestionType.SHORT_ANSWER,
            difficulty=DifficultyLevel.MEDIUM,
            template="Explain briefly: {question_text}",
            variables=["question_text"],
            example="Explain briefly: What is the difference between supervised and unsupervised learning?",
            tags=["basic", "short-answer", "explanation"]
        )
        
        templates["sa_compare"] = QuestionTemplate(
            name="Comparison Short Answer",
            description="Compare and contrast question",
            question_type=QuestionType.SHORT_ANSWER,
            difficulty=DifficultyLevel.HARD,
            template="Compare and contrast: {concept_a} and {concept_b}. Provide specific examples.",
            variables=["concept_a", "concept_b"],
            example="Compare and contrast: supervised learning and unsupervised learning. Provide specific examples.",
            tags=["comparison", "short-answer", "analysis"]
        )
        
        # Fill in the Blank Templates
        templates["fib_basic"] = QuestionTemplate(
            name="Basic Fill in the Blank",
            description="Simple fill in the blank",
            question_type=QuestionType.FILL_BLANK,
            difficulty=DifficultyLevel.EASY,
            template="Fill in the blank: {sentence_with_blank}",
            variables=["sentence_with_blank"],
            example="Fill in the blank: The capital of France is _____.",
            tags=["basic", "fill-blank", "simple"]
        )
        
        templates["fib_multiple"] = QuestionTemplate(
            name="Multiple Blanks",
            description="Fill in multiple blanks",
            question_type=QuestionType.FILL_BLANK,
            difficulty=DifficultyLevel.MEDIUM,
            template="Fill in the blanks: {sentence_with_multiple_blanks}",
            variables=["sentence_with_multiple_blanks"],
            example="Fill in the blanks: In machine learning, _____ is used to prevent _____.",
            tags=["fill-blank", "multiple", "medium"]
        )
        
        # Essay Templates
        templates["essay_basic"] = QuestionTemplate(
            name="Basic Essay",
            description="Standard essay question",
            question_type=QuestionType.ESSAY,
            difficulty=DifficultyLevel.HARD,
            template="Write a comprehensive essay on: {topic}. Include relevant examples and evidence.",
            variables=["topic"],
            example="Write a comprehensive essay on: The impact of artificial intelligence on modern society. Include relevant examples and evidence.",
            tags=["essay", "comprehensive", "analysis"]
        )
        
        templates["essay_argument"] = QuestionTemplate(
            name="Argumentative Essay",
            description="Essay requiring argument and counter-argument",
            question_type=QuestionType.ESSAY,
            difficulty=DifficultyLevel.EXPERT,
            template="Write an argumentative essay on: {topic}. Present both sides of the argument and defend your position.",
            variables=["topic"],
            example="Write an argumentative essay on: Whether autonomous vehicles should be allowed on public roads. Present both sides of the argument and defend your position.",
            tags=["essay", "argumentative", "expert"]
        )
        
        # Numerical Templates
        templates["numerical_basic"] = QuestionTemplate(
            name="Basic Numerical",
            description="Simple numerical calculation",
            question_type=QuestionType.NUMERICAL,
            difficulty=DifficultyLevel.MEDIUM,
            template="Calculate: {calculation_question}",
            variables=["calculation_question"],
            example="Calculate: What is 15% of 200?",
            tags=["numerical", "calculation", "basic"]
        )
        
        # Code Snippet Templates
        templates["code_basic"] = QuestionTemplate(
            name="Code Analysis",
            description="Analyze code snippet",
            question_type=QuestionType.CODE_SNIPPET,
            difficulty=DifficultyLevel.HARD,
            template="Analyze the following code and explain what it does:\n{code_snippet}",
            variables=["code_snippet"],
            example="Analyze the following code and explain what it does:\n```python\ndef factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)\n```",
            tags=["code", "analysis", "programming"]
        )
        
        return templates
    
    def get_available_templates(self, question_type: Optional[QuestionType] = None, 
                              difficulty: Optional[DifficultyLevel] = None) -> List[QuestionTemplate]:
        """Get available templates filtered by type and difficulty"""
        available = []
        
        for template in self.templates.values():
            if question_type and template.question_type != question_type:
                continue
            if difficulty and template.difficulty != difficulty:
                continue
            available.append(template)
        
        return available
    
    def create_custom_template(self, name: str, description: str, question_type: QuestionType,
                             difficulty: DifficultyLevel, template: str, variables: List[str],
                             example: str, tags: List[str]) -> str:
        """Create a custom template"""
        template_id = f"custom_{len(self.templates)}"
        
        new_template = QuestionTemplate(
            name=name,
            description=description,
            question_type=question_type,
            difficulty=difficulty,
            template=template,
            variables=variables,
            example=example,
            tags=tags
        )
        
        self.templates[template_id] = new_template
        return template_id
    
    def apply_template(self, template_id: str, variables: Dict[str, str]) -> str:
        """Apply a template with given variables"""
        if template_id not in self.templates:
            raise ValueError(f"Template {template_id} not found")
        
        template = self.templates[template_id]
        result = template.template
        
        for var in template.variables:
            if var in variables:
                result = result.replace(f"{{{var}}}", variables[var])
            else:
                result = result.replace(f"{{{var}}}", f"[{var}]")
        
        return result
    
    def get_difficulty_controls(self) -> Dict[str, Any]:
        """Get difficulty control settings"""
        return {
            "vocabulary_complexity": st.slider(
                "Vocabulary Complexity",
                min_value=1,
                max_value=10,
                value=5,
                help="Control the complexity of vocabulary used"
            ),
            "sentence_structure": st.slider(
                "Sentence Structure Complexity",
                min_value=1,
                max_value=10,
                value=5,
                help="Control sentence length and complexity"
            ),
            "concept_depth": st.slider(
                "Concept Depth",
                min_value=1,
                max_value=10,
                value=5,
                help="Control how deep the concepts go"
            ),
            "application_level": st.slider(
                "Application Level",
                min_value=1,
                max_value=10,
                value=5,
                help="Control practical application vs theoretical"
            )
        }
    
    def get_question_type_controls(self) -> Dict[str, Any]:
        """Get question type specific controls"""
        return {
            "multiple_choice_options": st.slider(
                "Number of Options",
                min_value=3,
                max_value=6,
                value=4,
                help="Number of options for multiple choice questions"
            ),
            "include_explanation": st.checkbox(
                "Include Explanation Requirement",
                value=False,
                help="Require students to explain their answers"
            ),
            "allow_multiple_answers": st.checkbox(
                "Allow Multiple Correct Answers",
                value=False,
                help="Allow questions with multiple correct answers"
            ),
            "word_limit": st.slider(
                "Word Limit for Short Answers",
                min_value=10,
                max_value=500,
                value=100,
                step=10,
                help="Maximum words for short answer questions"
            ),
            "essay_length": st.selectbox(
                "Essay Length",
                options=["Short (1-2 paragraphs)", "Medium (3-4 paragraphs)", "Long (5+ paragraphs)"],
                index=1,
                help="Expected length for essay questions"
            )
        }
    
    def get_content_focus_controls(self) -> Dict[str, Any]:
        """Get content focus controls"""
        return {
            "focus_areas": st.multiselect(
                "Focus Areas",
                options=["Key Concepts", "Definitions", "Examples", "Applications", "Analysis", "Synthesis", "Evaluation"],
                default=["Key Concepts", "Definitions", "Examples"],
                help="Areas to focus on when generating questions"
            ),
            "exclude_topics": st.text_area(
                "Exclude Topics",
                placeholder="Enter topics to exclude (one per line)",
                help="Topics to avoid when generating questions"
            ),
            "emphasize_topics": st.text_area(
                "Emphasize Topics",
                placeholder="Enter topics to emphasize (one per line)",
                help="Topics to give extra attention when generating questions"
            ),
            "learning_objectives": st.text_area(
                "Learning Objectives",
                placeholder="Enter specific learning objectives",
                help="Specific learning objectives to target"
            )
        }
    
    def get_advanced_controls(self) -> Dict[str, Any]:
        """Get advanced customization controls"""
        return {
            "question_style": st.selectbox(
                "Question Style",
                options=["Academic", "Practical", "Conversational", "Technical", "Creative"],
                index=0,
                help="Style of question presentation"
            ),
            "tone": st.selectbox(
                "Tone",
                options=["Neutral", "Encouraging", "Challenging", "Professional", "Friendly"],
                index=0,
                help="Tone of the questions"
            ),
            "include_hints": st.checkbox(
                "Include Hints",
                value=False,
                help="Include helpful hints with questions"
            ),
            "randomize_order": st.checkbox(
                "Randomize Question Order",
                value=True,
                help="Randomize the order of questions"
            ),
            "include_metadata": st.checkbox(
                "Include Question Metadata",
                value=True,
                help="Include difficulty, tags, and other metadata"
            )
        }
    
    def validate_custom_settings(self, settings: Dict[str, Any]) -> List[str]:
        """Validate custom settings and return error messages"""
        errors = []
        
        # Validate difficulty controls
        for key in ["vocabulary_complexity", "sentence_structure", "concept_depth", "application_level"]:
            if key in settings:
                value = settings[key]
                if not isinstance(value, int) or value < 1 or value > 10:
                    errors.append(f"Invalid {key}: must be integer between 1-10")
        
        # Validate question type controls
        if "multiple_choice_options" in settings:
            value = settings["multiple_choice_options"]
            if not isinstance(value, int) or value < 3 or value > 6:
                errors.append("Multiple choice options must be between 3-6")
        
        if "word_limit" in settings:
            value = settings["word_limit"]
            if not isinstance(value, int) or value < 10 or value > 500:
                errors.append("Word limit must be between 10-500")
        
        return errors
    
    def save_custom_settings(self, settings: Dict[str, Any], name: str) -> bool:
        """Save custom settings to file"""
        try:
            settings_file = "data/custom_settings.json"
            
            # Load existing settings
            existing_settings = {}
            try:
                with open(settings_file, 'r') as f:
                    existing_settings = json.load(f)
            except FileNotFoundError:
                pass
            
            # Add new settings
            existing_settings[name] = {
                "settings": settings,
                "created_at": str(st.session_state.get("timestamp", "unknown")),
                "description": f"Custom settings saved by user"
            }
            
            # Save to file
            with open(settings_file, 'w') as f:
                json.dump(existing_settings, f, indent=2)
            
            return True
        except Exception as e:
            st.error(f"Failed to save settings: {str(e)}")
            return False
    
    def load_custom_settings(self, name: str) -> Optional[Dict[str, Any]]:
        """Load custom settings from file"""
        try:
            settings_file = "data/custom_settings.json"
            
            with open(settings_file, 'r') as f:
                settings = json.load(f)
            
            if name in settings:
                return settings[name]["settings"]
            else:
                return None
        except FileNotFoundError:
            return None
        except Exception as e:
            st.error(f"Failed to load settings: {str(e)}")
            return None
    
    def get_saved_settings_names(self) -> List[str]:
        """Get list of saved settings names"""
        try:
            settings_file = "data/custom_settings.json"
            
            with open(settings_file, 'r') as f:
                settings = json.load(f)
            
            return list(settings.keys())
        except FileNotFoundError:
            return []
        except Exception:
            return []
    
    def display_template_selector(self) -> Optional[str]:
        """Display template selector in Streamlit"""
        st.subheader("📋 Question Templates")
        
        # Get available templates
        templates = self.get_available_templates()
        
        if not templates:
            st.warning("No templates available")
            return None
        
        # Group templates by type
        templates_by_type = {}
        for template in templates:
            q_type = template.question_type.value
            if q_type not in templates_by_type:
                templates_by_type[q_type] = []
            templates_by_type[q_type].append(template)
        
        # Display templates by type
        selected_template = None
        
        for q_type, type_templates in templates_by_type.items():
            st.write(f"**{q_type}**")
            
            for template in type_templates:
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.write(f"**{template.name}**")
                    st.caption(template.description)
                    st.caption(f"Difficulty: {template.difficulty.value}")
                
                with col2:
                    if st.button(f"Preview", key=f"preview_{template.name}"):
                        st.info(f"**Example:**\n{template.example}")
                
                with col3:
                    if st.button(f"Select", key=f"select_{template.name}"):
                        selected_template = template.name
        
        return selected_template
    
    def display_customization_panel(self) -> Dict[str, Any]:
        """Display the main customization panel"""
        st.subheader("🎛️ Question Customization")
        
        # Create tabs for different customization areas
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Difficulty", "🎯 Question Types", "📚 Content Focus", "⚙️ Advanced", "💾 Settings"
        ])
        
        all_settings = {}
        
        with tab1:
            st.write("**Difficulty Controls**")
            difficulty_settings = self.get_difficulty_controls()
            all_settings.update(difficulty_settings)
        
        with tab2:
            st.write("**Question Type Controls**")
            type_settings = self.get_question_type_controls()
            all_settings.update(type_settings)
        
        with tab3:
            st.write("**Content Focus Controls**")
            content_settings = self.get_content_focus_controls()
            all_settings.update(content_settings)
        
        with tab4:
            st.write("**Advanced Controls**")
            advanced_settings = self.get_advanced_controls()
            all_settings.update(advanced_settings)
        
        with tab5:
            st.write("**Settings Management**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Save Current Settings**")
                settings_name = st.text_input("Settings Name", placeholder="Enter a name for these settings")
                
                if st.button("💾 Save Settings") and settings_name:
                    if self.save_custom_settings(all_settings, settings_name):
                        st.success(f"✅ Settings saved as '{settings_name}'")
                    else:
                        st.error("❌ Failed to save settings")
            
            with col2:
                st.write("**Load Saved Settings**")
                saved_names = self.get_saved_settings_names()
                
                if saved_names:
                    selected_setting = st.selectbox("Select Settings", saved_names)
                    
                    if st.button("📂 Load Settings"):
                        loaded_settings = self.load_custom_settings(selected_setting)
                        if loaded_settings:
                            st.success(f"✅ Loaded settings: {selected_setting}")
                            # Update session state with loaded settings
                            st.session_state.update(loaded_settings)
                        else:
                            st.error("❌ Failed to load settings")
                else:
                    st.info("No saved settings found")
        
        return all_settings


# Convenience functions for Streamlit
def get_question_customizer() -> QuestionCustomizer:
    """Get or create question customizer instance"""
    if "question_customizer" not in st.session_state:
        st.session_state.question_customizer = QuestionCustomizer()
    
    return st.session_state.question_customizer


def display_customization_interface():
    """Display the main customization interface"""
    customizer = get_question_customizer()
    return customizer.display_customization_panel()


def get_customization_settings() -> Dict[str, Any]:
    """Get current customization settings"""
    customizer = get_question_customizer()
    return customizer.display_customization_panel() 