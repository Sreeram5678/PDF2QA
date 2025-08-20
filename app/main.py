import streamlit as st
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from config.settings import Config
from app.question_generator import QuestionGenerator
from app.question_customizer import get_question_customizer, display_customization_interface

def main():
    """Main Streamlit application with modern PDF2QA-inspired UI"""
    
    # Page configuration
    st.set_page_config(
        page_title="PDF2QA - AI Question Generator",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # CSS styling
    st.markdown("""
    <style>
    /* Advanced Design System */
    :root {
        --primary: #6366f1;
        --primary-light: #818cf8;
        --primary-dark: #4f46e5;
        --secondary: #8b5cf6;
        --accent: #06b6d4;
        --success: #10b981;
        --warning: #f59e0b;
        --error: #ef4444;
        --info: #3b82f6;
        
        --bg-primary: #ffffff;
        --bg-secondary: #f8fafc;
        --bg-tertiary: #f1f5f9;
        --bg-card: #ffffff;
        --bg-elevated: #f8fafc;
        --bg-glass: rgba(255, 255, 255, 0.8);
        --bg-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        
        --text-primary: #0f172a;
        --text-secondary: #334155;
        --text-muted: #64748b;
        --text-accent: #6366f1;
        --text-white: #ffffff;
        
        --border-primary: #e2e8f0;
        --border-secondary: #cbd5e1;
        --border-accent: #6366f1;
        --border-glass: rgba(255, 255, 255, 0.2);
        
        --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
        --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        --shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
        --shadow-glow: 0 0 20px rgba(99, 102, 241, 0.3);
        
        --gradient-primary: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        --gradient-secondary: linear-gradient(135deg, #06b6d4 0%, #6366f1 100%);
        --gradient-success: linear-gradient(135deg, #10b981 0%, #06b6d4 100%);
        --gradient-hero: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        --gradient-glass: linear-gradient(135deg, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0.05) 100%);
        
        --radius-sm: 0.375rem;
        --radius-md: 0.5rem;
        --radius-lg: 0.75rem;
        --radius-xl: 1rem;
        --radius-2xl: 1.5rem;
        --radius-full: 9999px;
        
        --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        --transition-fast: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
        --transition-slow: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Global styles with advanced typography */
    .main {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
        line-height: 1.6;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }
    
    /* Advanced Header with glassmorphism */
    .header-section {
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        padding: 2rem 0;
        border-bottom: 1px solid var(--border-glass);
        margin-bottom: 3rem;
        position: relative;
        overflow: hidden;
    }
    
    .header-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: var(--gradient-glass);
        pointer-events: none;
    }
    
    .header-content {
        display: flex;
        align-items: center;
        gap: 1.5rem;
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 2rem;
        position: relative;
        z-index: 1;
    }
    
    .logo-badge {
        background: var(--gradient-primary);
        color: var(--text-white);
        padding: 0.75rem 1.5rem;
        border-radius: var(--radius-full);
        font-weight: 700;
        font-size: 0.9rem;
        letter-spacing: 0.5px;
        box-shadow: var(--shadow-lg);
        position: relative;
        overflow: hidden;
    }
    
    .logo-badge::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: var(--transition);
    }
    
    .logo-badge:hover::before {
        left: 100%;
    }
    
    .main-title {
        font-size: 2.75rem;
        font-weight: 800;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        letter-spacing: -0.025em;
    }
    
    /* Enhanced Hero Section */
    .hero-section {
        max-width: 1200px;
        margin: 0 auto 4rem auto;
        padding: 0 2rem;
        text-align: center;
        position: relative;
    }
    
    .hero-section::before {
        content: '';
        position: absolute;
        top: -50px;
        left: -50px;
        right: -50px;
        bottom: -50px;
        background: var(--gradient-hero);
        opacity: 0.05;
        border-radius: var(--radius-2xl);
        z-index: -1;
    }
    
    .hero-title {
        font-size: 4rem;
        font-weight: 900;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 1.5rem;
        line-height: 1.1;
        letter-spacing: -0.025em;
    }
    
    .hero-subtitle {
        font-size: 1.4rem;
        color: var(--text-secondary);
        margin-bottom: 3rem;
        line-height: 1.6;
        max-width: 800px;
        margin-left: auto;
        margin-right: auto;
        font-weight: 400;
    }
    
    /* Advanced Upload Section with animations */
    .upload-section {
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 2px solid var(--border-glass);
        border-radius: var(--radius-2xl);
        padding: 4rem 3rem;
        text-align: center;
        margin-bottom: 2rem;
        transition: var(--transition);
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow-xl);
    }
    
    .upload-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: var(--gradient-glass);
        pointer-events: none;
    }
    
    .upload-section:hover {
        border-color: var(--primary);
        box-shadow: var(--shadow-2xl), var(--shadow-glow);
        transform: translateY(-4px);
    }
    
    .upload-icon {
        font-size: 5rem;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 2rem;
        display: block;
        animation: float 3s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .upload-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1rem;
        letter-spacing: -0.025em;
    }
    
    .upload-description {
        color: var(--text-secondary);
        margin-bottom: 2rem;
        line-height: 1.6;
        font-size: 1.1rem;
    }
    
    /* Enhanced File Status */
    .file-status {
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        padding: 1.5rem 2rem;
        border-radius: var(--radius-xl);
        margin: 1.5rem 0;
        border: 1px solid var(--border-glass);
        text-align: left;
        box-shadow: var(--shadow-lg);
        transition: var(--transition);
    }
    
    .file-status:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-xl);
    }
    
    .file-status-label {
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .file-status-value {
        color: var(--text-muted);
        font-size: 1rem;
        font-weight: 500;
    }
    
    /* Advanced Layout */
    .main-container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 0 2rem;
    }
    
    .content-grid {
        display: grid;
        grid-template-columns: 1fr 450px;
        gap: 3rem;
        margin-top: 2rem;
    }
    
    /* Enhanced Control Panel */
    .control-panel {
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-radius: var(--radius-2xl);
        border: 1px solid var(--border-glass);
        box-shadow: var(--shadow-2xl);
        overflow: hidden;
        transition: var(--transition);
    }
    
    .control-panel:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-2xl), var(--shadow-glow);
    }
    
    .panel-tabs {
        display: flex;
        background: var(--gradient-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-bottom: 1px solid var(--border-glass);
    }
    
    .panel-tab {
        flex: 1;
        padding: 1.25rem;
        text-align: center;
        background: transparent;
        border: none;
        color: var(--text-secondary);
        font-weight: 600;
        cursor: pointer;
        transition: var(--transition);
        border-bottom: 3px solid transparent;
        font-size: 1rem;
        letter-spacing: 0.025em;
    }
    
    .panel-tab.active {
        color: var(--primary);
        border-bottom-color: var(--primary);
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
    }
    
    .panel-tab:hover {
        color: var(--text-primary);
        background: var(--bg-glass);
    }
    
    .panel-content {
        padding: 2.5rem;
    }
    
    .panel-section {
        margin-bottom: 2.5rem;
    }
    
    .section-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        letter-spacing: -0.025em;
    }
    
    .form-group {
        margin-bottom: 2rem;
    }
    
    .form-label {
        display: block;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 0.75rem;
        font-size: 0.95rem;
        letter-spacing: 0.025em;
    }
    
    .form-input {
        width: 100%;
        padding: 1rem 1.25rem;
        border: 2px solid var(--border-primary);
        border-radius: var(--radius-lg);
        background: var(--bg-primary);
        color: var(--text-primary);
        transition: var(--transition);
        font-size: 1rem;
        font-weight: 500;
    }
    
    .form-input:focus {
        outline: none;
        border-color: var(--primary);
        box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1);
        transform: translateY(-1px);
    }
    
    .question-type-buttons {
        display: flex;
        gap: 0.75rem;
        margin-top: 1rem;
        flex-wrap: wrap;
    }
    
    .type-btn {
        background: var(--bg-elevated);
        color: var(--text-secondary);
        border: 2px solid var(--border-primary);
        padding: 0.75rem 1.25rem;
        border-radius: var(--radius-lg);
        font-size: 0.95rem;
        font-weight: 600;
        cursor: pointer;
        transition: var(--transition);
        letter-spacing: 0.025em;
        min-width: 80px;
        text-align: center;
    }
    
    .type-btn.active {
        background: var(--gradient-primary);
        color: var(--text-white);
        border-color: var(--primary);
        box-shadow: var(--shadow-lg);
        transform: translateY(-2px);
    }
    
    .type-btn:hover {
        border-color: var(--primary);
        color: var(--primary);
        transform: translateY(-1px);
        box-shadow: var(--shadow-md);
    }
    
    .type-btn.active:hover {
        color: var(--text-white);
        transform: translateY(-3px);
        box-shadow: var(--shadow-xl);
    }
    
    .action-buttons {
        display: flex;
        gap: 1rem;
        margin-top: 2.5rem;
    }
    
    .action-btn {
        flex: 1;
        padding: 1rem 1.5rem;
        border: none;
        border-radius: var(--radius-lg);
        font-weight: 700;
        cursor: pointer;
        transition: var(--transition);
        font-size: 1rem;
        letter-spacing: 0.025em;
        position: relative;
        overflow: hidden;
    }
    
    .action-btn::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: var(--transition);
    }
    
    .action-btn:hover::before {
        left: 100%;
    }
    
    .action-btn.primary {
        background: var(--gradient-primary);
        color: var(--text-white);
        box-shadow: var(--shadow-lg);
    }
    
    .action-btn.primary:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-xl), var(--shadow-glow);
    }
    
    .action-btn.secondary {
        background: var(--bg-glass);
        color: var(--text-secondary);
        border: 2px solid var(--border-primary);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
    }
    
    .action-btn.secondary:hover {
        background: var(--bg-secondary);
        color: var(--text-primary);
        transform: translateY(-2px);
        box-shadow: var(--shadow-md);
    }
    
    .checkbox-group {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-top: 1.25rem;
        padding: 1rem;
        background: var(--bg-secondary);
        border-radius: var(--radius-lg);
        border: 1px solid var(--border-primary);
    }
    
    .checkbox-input {
        width: 1.25rem;
        height: 1.25rem;
        accent-color: var(--primary);
        transform: scale(1.2);
    }
    
    .checkbox-label {
        color: var(--text-secondary);
        font-size: 1rem;
        font-weight: 500;
    }
    
    /* Advanced Animations */
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    .animate-slide-up {
        animation: slideInUp 0.6s ease-out;
    }
    
    .animate-fade-in {
        animation: fadeIn 0.8s ease-out;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Enhanced Responsive Design */
    @media (max-width: 1024px) {
        .content-grid {
            grid-template-columns: 1fr;
            gap: 2rem;
        }
        
        .hero-title {
            font-size: 3rem;
        }
        
        .panel-content {
            padding: 2rem;
        }
    }
    
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        
        .upload-section {
            padding: 3rem 2rem;
        }
        
        .action-buttons {
            flex-direction: column;
        }
        
        .question-type-buttons {
            justify-content: center;
        }
        
        .header-content {
            flex-direction: column;
            text-align: center;
            gap: 1rem;
        }
    }
    
    @media (max-width: 480px) {
        .main-container {
            padding: 0 1rem;
        }
        
        .hero-title {
            font-size: 2rem;
        }
        
        .upload-title {
            font-size: 1.5rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header section
    st.markdown("""
    <div class="header-section">
        <div class="header-content">
            <div class="logo-badge">
                <span style="display: inline-block; transform: rotate(-5deg);">🧠</span>
                PDF2QA
            </div>
            <h1 class="main-title">AI Question Generator</h1>
            <div style="margin-left: auto; display: flex; gap: 1rem; align-items: center;">
                <div style="background: rgba(255, 255, 255, 0.1); padding: 0.5rem 1rem; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2); font-size: 0.8rem; color: white;">
                    ✨ 
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 0.5rem 1rem; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2); font-size: 0.8rem; color: white;">
                    🚀 
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Main container
    st.markdown('<div class="main-container">', unsafe_allow_html=True)
    
    # Hero section - Simplified and reliable
    st.markdown("""
    <div class="hero-section">
        <h2 class="hero-title">Transform PDFs into Smart Quizzes</h2>
        <p class="hero-subtitle">Upload any document and watch AI generate intelligent, context-aware questions. Perfect for educators, students, and content creators. Export to multiple formats or customize on the fly.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards using Streamlit columns for better reliability
    st.markdown("### ✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: rgba(99, 102, 241, 0.05); border-radius: 15px; border: 1px solid rgba(99, 102, 241, 0.2);">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">🎯</div>
            <h4 style="color: #6366f1; font-weight: 600; margin-bottom: 0.5rem;">Smart Questions</h4>
            <p style="color: #64748b; font-size: 0.9rem; margin: 0;">AI-powered generation with context awareness</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: rgba(139, 92, 246, 0.05); border-radius: 15px; border: 1px solid rgba(139, 92, 246, 0.2);">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">⚡</div>
            <h4 style="color: #8b5cf6; font-weight: 600; margin-bottom: 0.5rem;">Instant Generation</h4>
            <p style="color: #64748b; font-size: 0.9rem; margin: 0;">Generate questions in seconds, not hours</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: rgba(6, 182, 212, 0.05); border-radius: 15px; border: 1px solid rgba(6, 182, 212, 0.2);">
            <div style="font-size: 2.5rem; margin-bottom: 1rem;">🔒</div>
            <h4 style="color: #06b6d4; font-weight: 600; margin-bottom: 0.5rem;">Privacy First</h4>
            <p style="color: #64748b; font-size: 0.9rem; margin: 0;">Your documents stay completely private</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Call to action
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: rgba(99, 102, 241, 0.05); border-radius: 15px; border: 1px solid rgba(99, 102, 241, 0.2); margin: 2rem 0;">
        <h3 style="color: #6366f1; margin-bottom: 1rem;">Ready to get started?</h3>
        <p style="color: #64748b; margin: 0;">Upload your first PDF below and experience the power of AI-driven question generation.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Content grid
    st.markdown('<div class="content-grid">', unsafe_allow_html=True)
    
    # Left column - Main content
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    
    # Upload section
    st.markdown("""
    <div class="upload-section">
        <div class="upload-icon">📄</div>
        <div class="upload-title">Ready to Transform Your PDF?</div>
        <div class="upload-description">Drag & drop your document here or click to browse. We'll analyze the content and generate intelligent questions tailored to your needs.</div>
        <div style="margin-top: 2rem; display: flex; justify-content: center; gap: 1rem; flex-wrap: wrap;">
            <div style="background: rgba(255, 255, 255, 0.1); padding: 0.75rem 1.5rem; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2); font-size: 0.9rem; color: var(--text-secondary);">
                📚 Academic Papers
            </div>
            <div style="background: rgba(255, 255, 255, 0.1); padding: 0.75rem 1.5rem; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2); font-size: 0.9rem; color: var(--text-secondary);">
                📖 Textbooks
            </div>
            <div style="background: rgba(255, 255, 255, 0.1); padding: 0.75rem 1.5rem; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.2); font-size: 0.9rem; color: var(--text-secondary);">
                📝 Reports
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader with working buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload a PDF file to generate questions from",
            label_visibility="collapsed"
        )
    
    # Working action buttons below the upload area
    if uploaded_file is None:
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col2:
            if st.button("📤 Upload PDF", use_container_width=True, type="primary"):
                st.info("Please use the file uploader above to select your PDF file")
        with col3:
            if st.button("📁 Browse", use_container_width=True):
                st.info("Please use the file uploader above to select your PDF file")
    
    # File status
    if uploaded_file is not None:
        st.markdown(f"""
        <div class="file-status">
            <div class="file-status-label">Selected file:</div>
            <div class="file-status-value">{uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="file-status">
            <div class="file-status-label">Selected file:</div>
            <div class="file-status-value">No file selected</div>
        </div>
        """, unsafe_allow_html=True)
    

    
    st.markdown('</div>', unsafe_allow_html=True)  # Close main-content
    
    # Right column - Control Panel
    st.markdown('<div class="control-panel">', unsafe_allow_html=True)
    
    # Panel tabs
    st.markdown("""
    <div class="panel-tabs">
        <button class="panel-tab active">Customize</button>
    </div>
    """, unsafe_allow_html=True)
    
    # Panel content
    st.markdown('<div class="panel-content">', unsafe_allow_html=True)
    
    # Customize Questions Panel
    st.markdown('<div class="panel-section">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🎯 Question Configuration</div>', unsafe_allow_html=True)
    
    # Number of questions with enhanced styling
    st.markdown('<div class="form-group">', unsafe_allow_html=True)
    st.markdown('<label class="form-label">📊 Number of Questions</label>', unsafe_allow_html=True)
    
    # Create a custom number input with better styling
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        max_questions = st.number_input(
            "Number of questions",
            min_value=5,
            max_value=50,
            value=10,
            step=5,
            help="Maximum questions to generate",
            label_visibility="collapsed"
        )
    with col2:
        st.markdown("""
        <div style="background: var(--gradient-primary); color: white; padding: 0.5rem; border-radius: 8px; text-align: center; font-weight: 600; font-size: 0.9rem;">
            {max_questions} Q's
        </div>
        """.format(max_questions=max_questions), unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div style="background: rgba(99, 102, 241, 0.1); color: var(--primary); padding: 0.5rem; border-radius: 8px; text-align: center; font-weight: 600; font-size: 0.9rem; border: 1px solid rgba(99, 102, 241, 0.2);">
            {max_questions * 2} min
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Difficulty with visual indicators
    st.markdown('<div class="form-group">', unsafe_allow_html=True)
    st.markdown('<label class="form-label">📈 Difficulty Level</label>', unsafe_allow_html=True)
    
    # Create difficulty selector with visual feedback
    difficulty_options = ["Easy", "Medium", "Hard", "Mixed"]
    difficulty_colors = {
        "Easy": "#10b981",
        "Medium": "#f59e0b", 
        "Hard": "#ef4444",
        "Mixed": "#6366f1"
    }
    
    col1, col2, col3, col4 = st.columns(4)
    difficulty = "Mixed"  # Default value
    
    for i, diff in enumerate(difficulty_options):
        with [col1, col2, col3, col4][i]:
            if st.button(
                diff,
                key=f"diff_{diff}",
                help=f"Set difficulty to {diff}",
                use_container_width=True
            ):
                difficulty = diff
                st.session_state.selected_difficulty = diff
    
    # Display selected difficulty with visual feedback
    if 'selected_difficulty' in st.session_state:
        difficulty = st.session_state.selected_difficulty
    
    st.markdown(f"""
    <div style="background: {difficulty_colors.get(difficulty, '#6366f1')}; color: white; padding: 0.75rem; border-radius: 12px; text-align: center; font-weight: 600; margin-top: 1rem; box-shadow: 0 4px 12px {difficulty_colors.get(difficulty, '#6366f1')}40;">
        🎯 Selected: {difficulty}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Question types with enhanced selection
    st.markdown('<div class="form-group">', unsafe_allow_html=True)
    st.markdown('<label class="form-label">🔤 Question Types</label>', unsafe_allow_html=True)
    
    # Create enhanced question type selection
    question_type_configs = {
        "Multiple Choice": {"icon": "🔘", "desc": "4 options, 1 correct", "color": "#6366f1"},
        "True/False": {"icon": "✅", "desc": "Binary choice", "color": "#10b981"},
        "Short Answer": {"icon": "✍️", "desc": "Open response", "color": "#f59e0b"}
    }
    
    # Create question type selection with better visual feedback
    col1, col2, col3 = st.columns(3)
    question_types = []
    
    with col1:
        mcq_selected = st.checkbox("MCQ", value=True, key="mcq_checkbox")
        if mcq_selected:
            question_types.append("Multiple Choice")
            st.markdown(f"""
            <div style="background: {question_type_configs['Multiple Choice']['color']}20; border: 2px solid {question_type_configs['Multiple Choice']['color']}; padding: 0.5rem; border-radius: 8px; text-align: center; margin-top: 0.5rem; font-size: 0.8rem; color: {question_type_configs['Multiple Choice']['color']}; font-weight: 600;">
                {question_type_configs['Multiple Choice']['icon']} {question_type_configs['Multiple Choice']['desc']}
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        tf_selected = st.checkbox("TF", value=False, key="tf_checkbox")
        if tf_selected:
            question_types.append("True/False")
            st.markdown(f"""
            <div style="background: {question_type_configs['True/False']['color']}20; border: 2px solid {question_type_configs['True/False']['color']}; padding: 0.5rem; border-radius: 8px; text-align: center; margin-top: 0.5rem; font-size: 0.8rem; color: {question_type_configs['True/False']['color']}; font-weight: 600;">
                {question_type_configs['True/False']['icon']} {question_type_configs['True/False']['desc']}
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        short_selected = st.checkbox("SHORT", value=False, key="short_checkbox")
        if short_selected:
            question_types.append("Short Answer")
            st.markdown(f"""
            <div style="background: {question_type_configs['Short Answer']['color']}20; border: 2px solid {question_type_configs['Short Answer']['color']}; padding: 0.5rem; border-radius: 8px; text-align: center; margin-top: 0.5rem; font-size: 0.8rem; color: {question_type_configs['Short Answer']['color']}; font-weight: 600;">
                {question_type_configs['Short Answer']['icon']} {question_type_configs['Short Answer']['desc']}
            </div>
            """, unsafe_allow_html=True)
    
    # Default to MCQ if none selected
    if not question_types:
        question_types = ["Multiple Choice"]
        mcq_selected = True
    
    # Display selected question types summary
    if question_types:
        st.markdown(f"""
        <div style="background: var(--bg-secondary); padding: 1rem; border-radius: 12px; margin-top: 1rem; border: 1px solid var(--border-primary);">
            <div style="font-weight: 600; color: var(--text-primary); margin-bottom: 0.5rem;">📋 Selected Types:</div>
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
                {''.join([f'<span style="background: {question_type_configs.get(qt, {}).get("color", "#6366f1")}20; color: {question_type_configs.get(qt, {}).get("color", "#6366f1")}; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem; font-weight: 500; border: 1px solid {question_type_configs.get(qt, {}).get("color", "#6366f1")}40;">{question_type_configs.get(qt, {}).get("icon", "❓")} {qt}</span>' for qt in question_types])}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Enhanced explanations section
    st.markdown('<div class="form-group">', unsafe_allow_html=True)
    st.markdown('<div class="checkbox-group">', unsafe_allow_html=True)
    include_explanations = st.checkbox("💡 Include explanations", value=True, key="explanations_checkbox")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if include_explanations:
        st.markdown("""
        <div style="background: rgba(6, 182, 212, 0.1); border: 1px solid rgba(6, 182, 212, 0.2); padding: 1rem; border-radius: 12px; margin-top: 1rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem; color: #06b6d4; font-weight: 600;">
                💡 Explanations Enabled
            </div>
            <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.5rem;">
                Each question will include detailed explanations to help users understand the reasoning behind the correct answer.
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Enhanced action buttons with progress indicators
    st.markdown('<div class="action-buttons">', unsafe_allow_html=True)
    
    # Generate button with enhanced styling
    generate_button = st.button(
        "🚀 Generate Questions",
        type="primary",
        use_container_width=True,
        help="Start generating questions"
    )
    
    # Reset button with confirmation
    if st.button("🔄 Reset All", use_container_width=True):
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Add configuration summary
    st.markdown(f"""
    <div style="background: var(--bg-glass); backdrop-filter: blur(20px); padding: 1.5rem; border-radius: 16px; margin-top: 2rem; border: 1px solid var(--border-glass); box-shadow: var(--shadow-lg);">
        <div style="font-weight: 700; color: var(--text-primary); margin-bottom: 1rem; font-size: 1.1rem;">📊 Configuration Summary</div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
            <div style="background: rgba(99, 102, 241, 0.1); padding: 1rem; border-radius: 12px; border: 1px solid rgba(99, 102, 241, 0.2);">
                <div style="font-weight: 600; color: var(--primary);">Questions</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">{max_questions}</div>
            </div>
            <div style="background: rgba(139, 92, 246, 0.1); padding: 1rem; border-radius: 12px; border: 1px solid rgba(139, 92, 246, 0.2);">
                <div style="font-weight: 600; color: var(--secondary);">Difficulty</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">{difficulty}</div>
            </div>
            <div style="background: rgba(6, 182, 212, 0.1); padding: 1rem; border-radius: 12px; border: 1px solid rgba(6, 182, 212, 0.2);">
                <div style="font-weight: 600; color: var(--accent);">Types</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">{len(question_types)}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close panel-section
    

    
    st.markdown('</div>', unsafe_allow_html=True)  # Close panel-content
    st.markdown('</div>', unsafe_allow_html=True)  # Close control-panel
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close content-grid
    
    # Store values in session state
    st.session_state.max_questions = max_questions
    st.session_state.question_types = question_types
    st.session_state.difficulty = difficulty
    st.session_state.include_explanations = include_explanations
    
    # Processing section (when generate is clicked)
    if generate_button and uploaded_file is not None:
        # Initialize question generator
        generator = QuestionGenerator()
        
        # Generate questions with minimal feedback
        with st.spinner("Generating questions..."):
            # Get custom settings if available
            custom_settings = st.session_state.get("custom_settings", {})
            
            result = generator.generate_questions(
                uploaded_file,
                num_questions=max_questions,
                question_types=question_types,
                custom_settings=custom_settings
            )
        
        if result and result.get('questions'):
            # Display results directly without extra styling
            st.success("Questions generated successfully!")
            generator.display_questions(result['questions'], result.get('ml_analytics'))
            
        else:
            st.error("Failed to generate questions. Please check your API keys and try again.")
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close main-container

if __name__ == "__main__":
    # Validate configuration
    if not Config.validate_config():
        st.warning("Please configure your API keys in the sidebar or environment variables")
    
    main() 