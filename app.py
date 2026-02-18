"""
ABSA Streamlit App - Aspect-Based Sentiment Analysis for Smartphone Reviews
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from config import APP_TITLE
from utils.model_loader import load_all_models
from utils.preprocessing import preprocess_text
from utils.prediction import predict_review
from utils.scraper import scrape_reviews


def apply_custom_css():
    st.markdown("""
        <style>
        /* Main background */
        .stApp {
            background-color: #2B2B2B;
        }
        
        /* Headers */
        h1, h2, h3 {
            color: #E0E0E0 !important;
        }
        
        /* Text input styling */
        .stTextArea textarea {
            background-color: #3A3A3A !important;
            color: #E0E0E0 !important;
            border-radius: 10px !important;
            border: 1px solid #4A4A4A !important;
        }
        
        .stTextInput input {
            background-color: #3A3A3A !important;
            color: #E0E0E0 !important;
            border-radius: 10px !important;
            border: 1px solid #4A4A4A !important;
        }
        
        /* Button styling */
        .stButton button {
            background-color: #6B8E23 !important;
            color: white !important;
            border-radius: 8px !important;
            padding: 10px 30px !important;
            font-weight: 600 !important;
            border: none !important;
        }
        
        .stButton button:hover {
            background-color: #556B2F !important;
        }
        
        /* Radio buttons */
        .stRadio > label {
            color: #E0E0E0 !important;
        }
        
        /* File uploader */
        .stFileUploader {
            background-color: #3A3A3A !important;
            border-radius: 10px !important;
            padding: 20px !important;
        }
        
        /* Data frame */
        .stDataFrame {
            background-color: #3A3A3A !important;
        }
        
        /* Expander */
        .streamlit-expanderHeader {
            background-color: #3A3A3A !important;
            color: #E0E0E0 !important;
            border-radius: 8px !important;
        }
        
        /* Metrics */
        .stMetric {
            background-color: #3A3A3A !important;
            padding: 15px !important;
            border-radius: 8px !important;
        }
        
        .stMetric label {
            color: #B0B0B0 !important;
        }
        
        .stMetric .metric-value {
            color: #E0E0E0 !important;
        }
        
        /* Download button */
        .stDownloadButton button {
            background-color: #4A90E2 !important;
            color: white !important;
            border-radius: 8px !important;
        }
        
        /* Info boxes */
        .stAlert {
            background-color: #3A3A3A !important;
            color: #E0E0E0 !important;
            border-radius: 8px !important;
        }
        
        /* Divider */
        hr {
            border-color: #4A4A4A !important;
        }
        </style>
    """, unsafe_allow_html=True)


def process_single_review(text, models):
    """Process a single review text"""
    aspect_model, sentiment_model, ft_model, label_encoder = models
    
    result = predict_review(
        text, aspect_model, sentiment_model, ft_model, label_encoder
    )
    
    return result


def process_dataframe(df, models):
    """Process a DataFrame of reviews"""
    results = []
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, row in df.iterrows():
        status_text.text(f"Processing review {idx + 1}/{len(df)}...")
        
        result = process_single_review(row['Review Message'], models)
        result['Product Rating'] = row.get('Product Rating', None)
        results.append(result)
        
        progress_bar.progress((idx + 1) / len(df))
    
    status_text.empty()
    progress_bar.empty()
    
    return pd.DataFrame(results)


def display_single_result(result):
    """Display results for a single review"""
    st.markdown("### 📊 Hasil Analisis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎯 Aspek Produk")
        st.metric(
            "Kategori Aspek", 
            result['aspect'],
            delta=f"{result['aspect_confidence']*100:.1f}% confidence"
        )
        
        with st.expander("Lihat Semua Probabilitas Aspek"):
            aspect_df = pd.DataFrame([
                {'Aspek': k, 'Probabilitas': f"{v*100:.2f}%"}
                for k, v in sorted(
                    result['aspect_probabilities'].items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )
            ])
            st.dataframe(aspect_df, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("#### 😊 Sentimen")
        sentiment_emoji = "😊" if result['sentiment'] == "Positif" else "😞"
        st.metric(
            "Sentimen", 
            f"{sentiment_emoji} {result['sentiment']}",
            delta=f"{result['sentiment_confidence']*100:.1f}% confidence"
        )
         
        with st.expander("Lihat Probabilitas Sentimen"):
            sent_df = pd.DataFrame([
                {'Sentimen': k, 'Probabilitas': f"{v*100:.2f}%"}
                for k, v in result['sentiment_probabilities'].items()
            ])
            st.dataframe(sent_df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    st.markdown("**Teks Asli:**")
    st.info(result['original_text'])
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Teks Terproses (Aspek):**")
        st.info(result['aspect_preprocessed'])
    with col2:
        st.markdown("**Teks Terproses (Sentimen):**")
        st.info(result['sentiment_preprocessed'])


def display_batch_results(results_df):
    """Display results for batch processing"""
    st.markdown("### 📊 Hasil Analisis Batch")

    col1, col2, col3, col4 = st.columns(4)
    
    total = len(results_df)
    positive = len(results_df[results_df['sentiment'] == 'Positif'])
    negative = total - positive
    avg_rating = results_df['Product Rating'].mean() if 'Product Rating' in results_df else 0
    
    with col1:
        st.metric("📝 Total Review", f"{total:,}")
    with col2:
        st.metric("😊 Positif", f"{positive:,}", delta=f"{positive/total*100:.1f}%")
    with col3:
        st.metric("😞 Negatif", f"{negative:,}", delta=f"{negative/total*100:.1f}%", delta_color="inverse")
    with col4:
        if avg_rating > 0:
            st.metric("⭐ Rata-rata Rating", f"{avg_rating:.2f}/5")
    
    st.markdown("---")

    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("#### Distribusi Sentimen")
        sentiment_counts = results_df['sentiment'].value_counts()
        colors = ['#10b981' if 'Positif' in idx else '#ef4444' for idx in sentiment_counts.index]
        
        fig_pie = go.Figure(data=[go.Pie(
            labels=sentiment_counts.index,
            values=sentiment_counts.values,
            marker=dict(colors=colors),
            hole=0.4,
            textinfo='label+percent',
            textfont_size=14
        )])
        fig_pie.update_layout(
            showlegend=True,
            height=350,
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#E0E0E0')
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_right:
        st.markdown("#### Distribusi Aspek")
        aspect_counts = results_df['aspect'].value_counts().head(7)
        
        fig_bar = go.Figure(data=[go.Bar(
            x=aspect_counts.values,
            y=aspect_counts.index,
            orientation='h',
            marker_color='#6B8E23',
            text=aspect_counts.values,
            textposition='auto',
        )])
        fig_bar.update_layout(
            height=350,
            margin=dict(t=20, b=40, l=20, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#E0E0E0'),
            xaxis=dict(gridcolor='#4A4A4A'),
            yaxis=dict(gridcolor='#4A4A4A')
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.markdown("#### 📊 Distribusi Sentimen per Aspek")

    aspect_sentiment = pd.crosstab(results_df['aspect'], results_df['sentiment'])

    fig_aspect_sentiment = go.Figure()

    colors = {'Positif': '#10b981', 'Negatif': '#ef4444'}
    for sentiment in aspect_sentiment.columns:
        fig_aspect_sentiment.add_trace(go.Bar(
            name=sentiment,
            x=aspect_sentiment.index,
            y=aspect_sentiment[sentiment],
            marker_color=colors.get(sentiment, '#6B8E23'),
            text=aspect_sentiment[sentiment],
            textposition='auto',
            width=0.5 
        ))
    
    fig_aspect_sentiment.update_layout(
        barmode='stack',
        xaxis_title="Aspek",
        yaxis_title="Jumlah Review",
        height=400,
        margin=dict(t=20, b=40, l=20, r=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E0E0E0'),
        xaxis=dict(gridcolor='#4A4A4A'),
        yaxis=dict(gridcolor='#4A4A4A'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    st.plotly_chart(fig_aspect_sentiment, use_container_width=True)

    
    st.markdown("---")
    
    st.markdown("### 📋 Data Detail")

    display_columns = ['original_text', 'aspect_preprocessed', 'sentiment_preprocessed',
                      'aspect', 'aspect_confidence', 'sentiment', 'sentiment_confidence']
    if 'Product Rating' in results_df.columns:
        display_columns.insert(0, 'Product Rating')
    
    display_df = results_df[display_columns].copy()
    column_names = {
        'original_text': 'Original Text',
        'aspect_preprocessed': 'Preprocessed (Aspect)',
        'sentiment_preprocessed': 'Preprocessed (Sentiment)',
        'aspect': 'Aspect',
        'aspect_confidence': 'Aspect Confidence',
        'sentiment': 'Sentiment',
        'sentiment_confidence': 'Sentiment Confidence',
        'Product Rating': 'Product Rating'
    }
    display_df.columns = [column_names.get(col, col) for col in display_df.columns]
    
    if 'Aspect Confidence' in display_df.columns:
        display_df['Aspect Confidence'] = display_df['Aspect Confidence'].apply(
            lambda x: f"{x*100:.1f}%"
        )
    if 'Sentiment Confidence' in display_df.columns:
        display_df['Sentiment Confidence'] = display_df['Sentiment Confidence'].apply(
            lambda x: f"{x*100:.1f}%"
        )
    
    st.dataframe(display_df, use_container_width=True, height=400)

    csv = results_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "⬇️ Download Hasil Analisis (CSV)", 
        csv, 
        "absa_results.csv", 
        "text/csv",
        type="primary"
    )


def main():
    st.set_page_config(
        page_title="ABSA - Smartphone Reviews",
        page_icon="📱",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    apply_custom_css()

    st.markdown(f"<h1 style='text-align: center;'>{APP_TITLE}</h1>", 
                unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    with st.spinner("⏳ Loading models..."):
        models = load_all_models()
        aspect_model, sentiment_model, ft_model, label_encoder = models

    if not all(models):
        st.error("❌ Error loading models. Please ensure all model files are present.")
        st.stop()
    
    st.success("✅ Models loaded successfully!")
    
    st.markdown("---")

    input_mode = st.radio(
        "Pilih Mode Input:",
        ["Kalimat", "Link", "CSV", "🔒 Admin"],
        horizontal=True,
        label_visibility="collapsed"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)

    if input_mode == "Kalimat":
        user_input = st.text_area(
            "Ketik ulasan di sini",
            height=150,
            placeholder="Contoh: Hp bagus kualitas bagus tapi pengiriman lambat",
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            predict_button = st.button("Predict", use_container_width=True, type="primary")
        
        if predict_button:
            if user_input.strip():
                with st.spinner("🔍 Analyzing..."):
                    result = process_single_review(user_input, models)
                
                display_single_result(result)
            else:
                st.warning("⚠️ Mohon masukkan teks ulasan terlebih dahulu.")
    
    elif input_mode == "Link":
        url_input = st.text_input(
            "Masukkan link Tokopedia di sini",
            placeholder="https://www.tokopedia.com/...",
            label_visibility="collapsed"
        )
        
        with st.expander("🕷️ Status Scraping", expanded=False):
            status_container = st.container()
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            predict_button = st.button("Predict", use_container_width=True, type="primary")
        
        if predict_button:
            if url_input.strip():
                try:
                    df = scrape_reviews(url_input, status_container)
                    
                    if df.empty:
                        st.warning("⚠️ Tidak ada review yang ditemukan.")
                    else:
                        with st.spinner("🧠 Analyzing reviews..."):
                            results_df = process_dataframe(df, models)
                        
                        display_batch_results(results_df)
                
                except Exception as e:
                    status_container.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Mohon masukkan URL Tokopedia terlebih dahulu.")
    
    elif input_mode == "CSV":
        uploaded_file = st.file_uploader(
            "Upload file CSV",
            type=['csv'],
            label_visibility="collapsed"
        )
        
        if uploaded_file:
            st.info(f"📄 File uploaded: **{uploaded_file.name}**")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            predict_button = st.button("Predict", use_container_width=True, type="primary")
        
        if predict_button:
            if uploaded_file:
                try:
                    df = pd.read_csv(uploaded_file)

                    if 'Review Message' not in df.columns:
                        st.error("❌ CSV harus memiliki kolom 'Review Message'")
                    else:
                        st.success(f"✅ Loaded {len(df)} reviews from CSV")

                        with st.spinner("🧠 Analyzing reviews..."):
                            results_df = process_dataframe(df, models)
                        
                        display_batch_results(results_df)
                
                except Exception as e:
                    st.error(f"❌ Error reading CSV: {str(e)}")
            else:
                st.warning("⚠️ Mohon upload file CSV terlebih dahulu.")
    
    else:
        from utils.evaluation import (
            load_evaluation_dataset,
            evaluate_models,
            calculate_sentiment_metrics,
            calculate_aspect_metrics,
            create_confusion_matrix_plot,
            create_metrics_table
        )
        from utils.model_management import (
            get_model_info,
            update_model,
            validate_model_file,
            list_backups,
            restore_backup
        )
        from config import (
            ASPECT_MODEL_PATH,
            SENTIMENT_MODEL_PATH,
            FASTTEXT_MODEL_PATH,
            LABEL_ENCODER_PATH
        )
        
        st.markdown("### 🔒 Admin Panel")

        if 'admin_authenticated' not in st.session_state:
            st.session_state.admin_authenticated = False
        
        if not st.session_state.admin_authenticated:
            password = st.text_input("Enter admin password:", type="password")
            if st.button("Login"):
                if password == "admin123":
                    st.session_state.admin_authenticated = True
                    st.rerun()
                else:
                    st.error("❌ Incorrect password")
        else:
            admin_tab1, admin_tab2 = st.tabs(["📊 Model Evaluation", "⚙️ Model Management"])
            
            with admin_tab1:
                st.markdown("#### Model Evaluation")
                
                if st.button("🚀 Run Evaluation", type="primary"):
                    with st.spinner("Loading evaluation dataset..."):
                        eval_df = load_evaluation_dataset()
                    
                    if eval_df is not None:
                        st.success(f"✅ Loaded {len(eval_df)} samples")
                        
                        with st.spinner("Running predictions..."):
                            results_df = evaluate_models(eval_df, models)
                        
                        st.markdown("---")

                        st.markdown("### 😊 Sentiment Model Evaluation")
                        sent_metrics = calculate_sentiment_metrics(results_df)
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Accuracy", f"{sent_metrics['accuracy']:.3f}")
                        with col2:
                            st.metric("Precision", f"{sent_metrics['macro_precision']:.3f}")
                        with col3:
                            st.metric("Recall", f"{sent_metrics['macro_recall']:.3f}")
                        with col4:
                            st.metric("F1-Score", f"{sent_metrics['macro_f1']:.3f}")
                        
                        col_left, col_right = st.columns(2)
                        
                        with col_left:
                            st.markdown("##### Confusion Matrix")
                            fig_sent = create_confusion_matrix_plot(
                                sent_metrics['confusion_matrix'],
                                sent_metrics['labels'],
                                "Sentiment Confusion Matrix"
                            )
                            st.plotly_chart(fig_sent, use_container_width=True)
                        
                        with col_right:
                            st.markdown("##### Per-Class Metrics")
                            sent_table = create_metrics_table(sent_metrics, "Sentiment")
                            st.dataframe(sent_table, use_container_width=True, hide_index=True)
                        
                        with st.expander("📋 Detailed Classification Report"):
                            st.text(sent_metrics['classification_report'])
                        
                        st.markdown("---")

                        st.markdown("### 🎯 Aspect Model Evaluation")
                        aspect_metrics = calculate_aspect_metrics(results_df)
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Accuracy", f"{aspect_metrics['accuracy']:.3f}")
                        with col2:
                            st.metric("Precision", f"{aspect_metrics['macro_precision']:.3f}")
                        with col3:
                            st.metric("Recall", f"{aspect_metrics['macro_recall']:.3f}")
                        with col4:
                            st.metric("F1-Score", f"{aspect_metrics['macro_f1']:.3f}")
                        
                        st.markdown("##### Confusion Matrix")
                        fig_aspect = create_confusion_matrix_plot(
                            aspect_metrics['confusion_matrix'],
                            aspect_metrics['labels'],
                            "Aspect Confusion Matrix"
                        )
                        st.plotly_chart(fig_aspect, use_container_width=True)
                        
                        st.markdown("##### Per-Class Metrics")
                        aspect_table = create_metrics_table(aspect_metrics, "Aspect")
                        st.dataframe(aspect_table, use_container_width=True, hide_index=True)
                        
                        with st.expander("📋 Detailed Classification Report"):
                            st.text(aspect_metrics['classification_report'])

                        st.markdown("---")
                        csv = results_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            "⬇️ Download Evaluation Results (CSV)",
                            csv,
                            "evaluation_results.csv",
                            "text/csv"
                        )
                    else:
                        st.error("❌ Failed to load evaluation dataset")
            
            with admin_tab2:
                st.markdown("#### Model Management")

                st.markdown("##### 📋 Current Models")
                model_info = get_model_info()
                st.table(model_info)
                
                st.markdown("---")

                st.markdown("##### ⬆️ Upload New Models")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Aspect Model**")
                    aspect_file = st.file_uploader("Upload .keras file", type=['keras'], key="aspect")
                    if aspect_file and st.button("Update Aspect Model"):
                        is_valid, msg = validate_model_file(aspect_file, '.keras')
                        if is_valid:
                            success, result_msg = update_model(aspect_file, ASPECT_MODEL_PATH)
                            if success:
                                st.success(result_msg)
                                st.info("🔄 Please restart the app to load the new model")
                            else:
                                st.error(result_msg)
                        else:
                            st.error(msg)
                    
                    st.markdown("**FastText Model**")
                    ft_file = st.file_uploader("Upload .bin file", type=['bin'], key="fasttext")
                    if ft_file and st.button("Update FastText Model"):
                        is_valid, msg = validate_model_file(ft_file, '.bin')
                        if is_valid:
                            success, result_msg = update_model(ft_file, FASTTEXT_MODEL_PATH)
                            if success:
                                st.success(result_msg)
                                st.info("🔄 Please restart the app to load the new model")
                            else:
                                st.error(result_msg)
                        else:
                            st.error(msg)
                
                with col2:
                    st.markdown("**Sentiment Model**")
                    sent_file = st.file_uploader("Upload .keras file", type=['keras'], key="sentiment")
                    if sent_file and st.button("Update Sentiment Model"):
                        is_valid, msg = validate_model_file(sent_file, '.keras')
                        if is_valid:
                            success, result_msg = update_model(sent_file, SENTIMENT_MODEL_PATH)
                            if success:
                                st.success(result_msg)
                                st.info("🔄 Please restart the app to load the new model")
                            else:
                                st.error(result_msg)
                        else:
                            st.error(msg)
                    
                    st.markdown("**Label Encoder**")
                    le_file = st.file_uploader("Upload .pkl file", type=['pkl'], key="labelencoder")
                    if le_file and st.button("Update Label Encoder"):
                        is_valid, msg = validate_model_file(le_file, '.pkl')
                        if is_valid:
                            success, result_msg = update_model(le_file, LABEL_ENCODER_PATH)
                            if success:
                                st.success(result_msg)
                                st.info("🔄 Please restart the app to load the new model")
                            else:
                                st.error(result_msg)
                        else:
                            st.error(msg)
                
                st.markdown("---")

                st.markdown("##### 💾 Model Backups")
                backups = list_backups()
                
                if backups:
                    backup_df = pd.DataFrame(backups)
                    st.dataframe(backup_df[['File', 'Size (MB)', 'Created']], use_container_width=True, hide_index=True)
                else:
                    st.info("No backups available")

            if st.button("🚪 Logout"):
                st.session_state.admin_authenticated = False
                st.rerun()


if __name__ == "__main__":
    main()
