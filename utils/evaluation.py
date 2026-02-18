import pandas as pd
import numpy as np
import plotly.figure_factory as ff
import plotly.graph_objects as go
from sklearn.metrics import (
    confusion_matrix, 
    accuracy_score, 
    precision_recall_fscore_support,
    classification_report
)
from utils.prediction import predict_review


def load_evaluation_dataset(filepath='random_reviews_with_sentiment_topic.csv'):
    try:
        df = pd.read_csv(filepath)
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None


def evaluate_models(df, models):
    results = []
    
    for idx, row in df.iterrows():
        review_text = row['Review Message']
        true_sentiment = row['Sentiment']
        true_aspect = row['Topic_Name']

        prediction = predict_review(
            review_text,
            models[0],
            models[1],
            models[2],
            models[3]
        )
        
        results.append({
            'review': review_text,
            'true_sentiment': 'Positif' if true_sentiment == 1 else 'Negatif',
            'pred_sentiment': prediction['sentiment'],
            'sentiment_confidence': prediction['sentiment_confidence'],
            'true_aspect': true_aspect,
            'pred_aspect': prediction['aspect'],
            'aspect_confidence': prediction['aspect_confidence']
        })
    
    return pd.DataFrame(results)


def calculate_sentiment_metrics(results_df):
    y_true = results_df['true_sentiment'].values
    y_pred = results_df['pred_sentiment'].values
    
    labels = ['Negatif', 'Positif']
    
    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    
    macro_precision, macro_recall, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average='macro', zero_division=0
    )
    
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    
    return {
        'accuracy': accuracy,
        'labels': labels,
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'support': support,
        'macro_precision': macro_precision,
        'macro_recall': macro_recall,
        'macro_f1': macro_f1,
        'confusion_matrix': cm,
        'classification_report': classification_report(y_true, y_pred, labels=labels, zero_division=0)
    }


def calculate_aspect_metrics(results_df):

    y_true = results_df['true_aspect'].values
    y_pred = results_df['pred_aspect'].values
    
    labels = sorted(list(set(y_true) | set(y_pred)))
    
    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    
    macro_precision, macro_recall, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average='macro', zero_division=0
    )
    
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    
    return {
        'accuracy': accuracy,
        'labels': labels,
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'support': support,
        'macro_precision': macro_precision,
        'macro_recall': macro_recall,
        'macro_f1': macro_f1,
        'confusion_matrix': cm,
        'classification_report': classification_report(y_true, y_pred, labels=labels, zero_division=0)
    }


def create_confusion_matrix_plot(cm, labels, title):

    z_text = [[str(y) for y in x] for x in cm]

    fig = ff.create_annotated_heatmap(
        z=cm,
        x=labels,
        y=labels,
        annotation_text=z_text,
        colorscale='Blues',
        showscale=True
    )
    
    fig.update_layout(
        title=title,
        xaxis_title='Predicted',
        yaxis_title='Actual',
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E0E0E0'),
        xaxis=dict(side='bottom')
    )
    
    fig['layout']['yaxis']['autorange'] = 'reversed'
    
    return fig


def create_metrics_table(metrics, model_name):
    rows = []
    
    for i, label in enumerate(metrics['labels']):
        rows.append({
            'Class': label,
            'Precision': f"{metrics['precision'][i]:.3f}",
            'Recall': f"{metrics['recall'][i]:.3f}",
            'F1-Score': f"{metrics['f1'][i]:.3f}",
            'Support': int(metrics['support'][i])
        })
    
    rows.append({
        'Class': '**Macro Avg**',
        'Precision': f"**{metrics['macro_precision']:.3f}**",
        'Recall': f"**{metrics['macro_recall']:.3f}**",
        'F1-Score': f"**{metrics['macro_f1']:.3f}**",
        'Support': sum(metrics['support'])
    })
    
    df = pd.DataFrame(rows)
    return df
