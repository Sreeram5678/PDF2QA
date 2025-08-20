import streamlit as st
from typing import List, Dict, Optional, Any
import pandas as pd

from app.pdf_processor import PDFProcessor
from app.api_manager import DualAPIManager
from app.ml_models import MLModels
from config.settings import Config


class QuestionGenerator:
    """Main question generation engine"""
    
    def __init__(self):
        self.config = Config()
        self.pdf_processor = PDFProcessor()
        self.api_manager = DualAPIManager()
        self.ml_models = MLModels()
    
    def generate_questions(self, pdf_file, num_questions: int = 10, question_types: List[str] = None, 
                         custom_settings: Dict[str, Any] = None) -> Dict:
        """
        Complete question generation pipeline
        
        Args:
            pdf_file: Streamlit uploaded file
            num_questions: Number of questions to generate
            question_types: List of question types to generate
            custom_settings: Custom settings for question generation
            
        Returns:
            Dictionary containing generated questions and metadata
        """
        if question_types is None:
            question_types = ["Multiple Choice", "True/False", "Short Answer"]
        
        # Apply custom settings if provided
        if custom_settings:
            self._apply_custom_settings(custom_settings)
        
        pdf_result = self.pdf_processor.process_pdf(pdf_file)
        
        if not pdf_result:
            return {}
        
        questions = self.api_manager.fallback_generate(
            pdf_result['cleaned_text'], 
            num_questions, 
            question_types
        )
        
        if not questions:
            return {}
        
        processed_questions = self._process_questions(questions, pdf_result)
        
        ranked_questions = self.ml_models.rank_questions(processed_questions, pdf_result['cleaned_text'])
        analytics = self.ml_models.generate_question_analytics(ranked_questions, pdf_result['cleaned_text'])
        
        processed_questions = ranked_questions
        
        result = {
            'questions': processed_questions,
            'pdf_metadata': pdf_result['metadata'],
            'pdf_stats': {
                'word_count': pdf_result['word_count'],
                'chunk_count': pdf_result['chunk_count'],
                'char_count': pdf_result['char_count']
            },
            'generation_stats': {
                'total_questions': len(processed_questions),
                'question_types': list(set(q['type'] for q in processed_questions)),
                'api_used': processed_questions[0]['source'] if processed_questions else 'Unknown'
            },
            'ml_analytics': analytics
        }
        
        return result
    
    def _process_questions(self, questions: List[Dict], pdf_result: Dict) -> List[Dict]:
        """Process and enhance generated questions"""
        processed_questions = []
        
        for i, question in enumerate(questions):
            # Add question number
            question['number'] = i + 1
            
            # Enhance question quality
            question = self._enhance_question(question, pdf_result)
            
            # Add difficulty estimation
            question['difficulty'] = self._estimate_difficulty(question)
            
            processed_questions.append(question)
        
        return processed_questions
    
    def _apply_custom_settings(self, custom_settings: Dict[str, Any]):
        """Apply custom settings to question generation"""
        # Store custom settings for use in generation
        self.custom_settings = custom_settings
        
        # Apply difficulty controls
        if "vocabulary_complexity" in custom_settings:
            self.vocabulary_complexity = custom_settings["vocabulary_complexity"]
        
        if "sentence_structure" in custom_settings:
            self.sentence_structure = custom_settings["sentence_structure"]
        
        if "concept_depth" in custom_settings:
            self.concept_depth = custom_settings["concept_depth"]
        
        if "application_level" in custom_settings:
            self.application_level = custom_settings["application_level"]
        
        # Apply question type controls
        if "multiple_choice_options" in custom_settings:
            self.multiple_choice_options = custom_settings["multiple_choice_options"]
        
        if "include_explanation" in custom_settings:
            self.include_explanation = custom_settings["include_explanation"]
        
        if "word_limit" in custom_settings:
            self.word_limit = custom_settings["word_limit"]
        
        # Apply content focus controls
        if "focus_areas" in custom_settings:
            self.focus_areas = custom_settings["focus_areas"]
        
        if "exclude_topics" in custom_settings:
            self.exclude_topics = custom_settings["exclude_topics"]
        
        if "emphasize_topics" in custom_settings:
            self.emphasize_topics = custom_settings["emphasize_topics"]
        
        # Apply advanced controls
        if "question_style" in custom_settings:
            self.question_style = custom_settings["question_style"]
        
        if "tone" in custom_settings:
            self.tone = custom_settings["tone"]
        
        if "include_hints" in custom_settings:
            self.include_hints = custom_settings["include_hints"]
    
    def _enhance_question(self, question: Dict, pdf_result: Dict) -> Dict:
        """Enhance question with additional metadata"""
        
        # Add question ID
        question['id'] = f"q_{question['number']:03d}"
        
        # Add timestamp
        import datetime
        question['generated_at'] = datetime.datetime.now().isoformat()
        
        # Add context from PDF
        question['pdf_filename'] = pdf_result['metadata']['filename']
        question['pdf_size_mb'] = pdf_result['metadata']['size_mb']
        
        # Enhance options for multiple choice
        if question['type'] == 'Multiple Choice' and question.get('options'):
            # Ensure we have exactly 4 options
            options = question['options']
            if len(options) < 4:
                # Add placeholder options if needed
                while len(options) < 4:
                    options.append(f"Option {chr(65 + len(options))}")
            elif len(options) > 4:
                # Truncate to 4 options
                options = options[:4]
            
            question['options'] = options
        
        return question
    
    def _estimate_difficulty(self, question: Dict) -> str:
        """Estimate question difficulty"""
        question_text = question.get('question', '').lower()
        
        # Simple difficulty estimation based on keywords and length
        easy_keywords = ['what', 'when', 'where', 'who', 'is', 'are', 'was', 'were']
        hard_keywords = ['why', 'how', 'explain', 'analyze', 'compare', 'evaluate', 'discuss']
        
        easy_count = sum(1 for word in easy_keywords if word in question_text)
        hard_count = sum(1 for word in hard_keywords if word in question_text)
        
        if hard_count > easy_count:
            return "Hard"
        elif easy_count > hard_count:
            return "Easy"
        else:
            return "Medium"
    
    def display_questions(self, questions: List[Dict], analytics: Dict = None):
        """Display generated questions in a nice format"""
        
        if not questions:
            st.warning("No questions to display")
            return
        
        # Display questions directly without tabs
        self._display_questions_tab(questions)
    
    def _display_questions_tab(self, questions: List[Dict]):
        """Display questions in a clean, simple format using Streamlit components"""
        
        # Questions header
        st.markdown(f"""
        <div style="text-align: center; margin-bottom: 32px; padding: 24px; background: linear-gradient(135deg, #f8fafc, #e2e8f0); border-radius: 16px; border: 1px solid #e2e8f0;">
            <h2 style="font-size: 28px; font-weight: 700; color: #1e293b; margin-bottom: 8px;">🎯 Generated Questions</h2>
            <p style="color: #64748b; font-size: 16px;">Successfully generated {len(questions)} questions from your PDF</p>
        </div>
        """, unsafe_allow_html=True)
        
        for i, question in enumerate(questions, 1):
            # Create a container for each question
            with st.container():
                # Question header with metadata
                col1, col2, col3 = st.columns([1, 3, 1])
                
                with col1:
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #7c3aed, #8b5cf6); color: white; padding: 8px 16px; border-radius: 20px; font-weight: 600; font-size: 14px; text-align: center;">
                        #{i}
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"**{question['question']}**")
                
                with col3:
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.markdown(f"""
                        <div style="background: #f8fafc; color: #475569; padding: 6px 12px; border-radius: 12px; font-size: 12px; font-weight: 500; border: 1px solid #e2e8f0; text-align: center;">
                            {question['type']}
                        </div>
                        """, unsafe_allow_html=True)
                    with col_b:
                        st.markdown(f"""
                        <div style="background: #fef3c7; color: #92400e; padding: 6px 12px; border-radius: 12px; font-size: 12px; font-weight: 500; border: 1px solid #fbbf24; text-align: center;">
                            {question['difficulty']}
                        </div>
                        """, unsafe_allow_html=True)
                
                # Display options for multiple choice questions
                if question['type'] == 'Multiple Choice' and question.get('options'):
                    st.markdown("**Options:**")
                    for j, option in enumerate(question['options']):
                        st.markdown(f"**{chr(65 + j)})** {option}")
                
                # Display answer if available
                if question.get('answer'):
                    with st.expander("✅ Answer", expanded=False):
                        st.markdown(f"**{question['answer']}**")
                
                # Source info
                st.caption(f"Generated by: {question.get('source', 'AI Question Generator')}")
                
                # Add some spacing between questions
                st.markdown("---")
    
    def _display_statistics_tab(self, questions: List[Dict]):
        """Display question statistics"""
        
        # Question type distribution
        type_counts = {}
        difficulty_counts = {}
        
        for question in questions:
            q_type = question['type']
            difficulty = question['difficulty']
            
            type_counts[q_type] = type_counts.get(q_type, 0) + 1
            difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Question Types")
            for q_type, count in type_counts.items():
                st.metric(q_type, count)
        
        with col2:
            st.subheader("Difficulty Levels")
            for difficulty, count in difficulty_counts.items():
                st.metric(difficulty, count)
    
    def _display_export_tab(self, questions: List[Dict]):
        """Display export options"""
        
        st.subheader("Export Options")
        
        # CSV Export
        if st.button("📊 Export to CSV"):
            df = pd.DataFrame(questions)
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="generated_questions.csv",
                mime="text/csv"
            )
        
        # JSON Export
        if st.button("📄 Export to JSON"):
            import json
            json_data = json.dumps(questions, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name="generated_questions.json",
                mime="application/json"
            )
        
        # Display raw data
        with st.expander("View Raw Data"):
            st.json(questions)
    
    def _display_ml_analytics_tab(self, questions: List[Dict], analytics: Dict = None):
        """Display ML analytics"""
        
        if not analytics:
            st.warning("No analytics data available")
            return
        
        st.subheader("🤖 Machine Learning Analytics")
        
        # Quality Scores
        st.write("**Quality Analysis**")
        quality_scores = analytics.get('quality_scores', {})
        
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Avg Overall", f"{quality_scores.get('average_overall', 0):.2f}")
        with col2:
            st.metric("Avg Relevance", f"{quality_scores.get('average_relevance', 0):.2f}")
        with col3:
            st.metric("Avg Clarity", f"{quality_scores.get('average_clarity', 0):.2f}")
        with col4:
            st.metric("Avg Difficulty", f"{quality_scores.get('average_difficulty', 0):.2f}")
        with col5:
            st.metric("Avg Completeness", f"{quality_scores.get('average_completeness', 0):.2f}")
        
        # Key Phrases
        st.write("**Key Phrases from Source**")
        key_phrases = analytics.get('key_phrases', [])
        if key_phrases:
            st.write(", ".join(key_phrases[:10]))
        else:
            st.info("No key phrases extracted")
        
        # Recommendations
        st.write("**AI Recommendations**")
        recommendations = analytics.get('recommendations', [])
        if recommendations:
            for rec in recommendations:
                st.info(f"💡 {rec}")
        else:
            st.success("✅ No specific recommendations needed")
        
        # Detailed Analytics
        with st.expander("📊 Detailed Analytics"):
            st.json(analytics)


# Convenience function for Streamlit
def generate_questions_from_pdf(pdf_file, num_questions: int = 10, question_types: List[str] = None):
    """Convenience function to generate questions from PDF"""
    generator = QuestionGenerator()
    return generator.generate_questions(pdf_file, num_questions, question_types) 