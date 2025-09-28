#!/usr/bin/env python3
"""
Enhanced Robust Medical Query Web Interface
Comprehensive web interface with Neo4j, LLM, patient ID lookup, and high accuracy testing
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
import logging

# Web framework
from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename

def fix_datetime_in_data(data):
    """Recursively convert DateTime objects to ISO format strings"""
    if isinstance(data, dict):
        return {key: fix_datetime_in_data(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [fix_datetime_in_data(item) for item in data]
    elif isinstance(data, datetime):
        return data.isoformat()
    elif hasattr(data, 'isoformat'):  # Handle Neo4j DateTime objects
        try:
            return data.isoformat()
        except:
            return str(data)
    else:
        return data

# Import our enhanced robust medical system
from enhanced_robust_medical_system import (
    EnhancedRobustMedicalSystem, 
    EnhancedQuery, 
    EnhancedResult,
    PatientCase
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'enhanced_robust_medical_rag_system_2024'

# Global system instance
medical_system = None

def initialize_system():
    """Initialize the enhanced medical system"""
    global medical_system
    if medical_system is None:
        logger.info("🚀 Initializing Enhanced Medical System...")
        medical_system = EnhancedRobustMedicalSystem()
        
        # Check if cases are already loaded in Neo4j
        try:
            with medical_system.neo4j_graph.driver.session() as session:
                result = session.run("MATCH (p:Patient) RETURN count(p) as patient_count")
                patient_count = result.single()['patient_count']
                
                if patient_count > 0:
                    logger.info(f"✅ Found {patient_count} patients already in Neo4j - skipping reload")
                    # Load cases from memory/Neo4j without reprocessing files
                    medical_system._load_cases_from_neo4j()
                else:
                    logger.info("📂 No patients found in Neo4j - loading 1000 cases...")
                    if medical_system.load_1000_cases_with_neo4j():
                        logger.info("✅ Successfully loaded 1000 cases and built Neo4j knowledge graph")
                    else:
                        logger.error("❌ Failed to load 1000 cases")
        except Exception as e:
            logger.error(f"❌ Error checking Neo4j: {e}")
            # Fallback to normal loading
            if medical_system.load_1000_cases_with_neo4j():
                logger.info("✅ Successfully loaded 1000 cases and built Neo4j knowledge graph")
            else:
                logger.error("❌ Failed to load 1000 cases")

@app.route('/')
def index():
    """Main page"""
    return render_template('enhanced_robust_interface.html')

@app.route('/api/patient_query', methods=['POST'])
def query_by_patient_id():
    """Handle patient ID-based queries"""
    try:
        data = request.get_json()
        patient_id = data.get('patient_id', '').strip()
        keywords = data.get('keywords', [])
        
        if not patient_id:
            return jsonify({
                'success': False,
                'error': 'Patient ID is required'
            })
        
        # Ensure system is initialized
        initialize_system()
        
        # Process patient query
        result = medical_system.query_by_patient_id(patient_id, keywords)
        
        # Fix DateTime objects for JSON serialization
        result = fix_datetime_in_data(result)
        
        return jsonify({
            'success': result['success'],
            'patient_id': result.get('patient_id'),
            'answer': result.get('answer', ''),
            'confidence': result.get('confidence', 0.0),
            'processing_time': result.get('processing_time', 0.0),
            'stages': result.get('stages', []),
            'neo4j_results': result.get('neo4j_results', []),
            'similar_cases': result.get('similar_cases', []),
            'error': result.get('error')
        })
        
    except Exception as e:
        logger.error(f"Patient query error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/keyword_query', methods=['POST'])
def query_by_keywords():
    """Handle keyword-based queries"""
    try:
        data = request.get_json()
        keywords = data.get('keywords', [])
        
        if not keywords:
            return jsonify({
                'success': False,
                'error': 'Keywords are required'
            })
        
        # Ensure system is initialized
        initialize_system()
        
        # Process keyword query
        result = medical_system.query_by_keywords(keywords)
        
        # Fix DateTime objects for JSON serialization
        result = fix_datetime_in_data(result)
        
        return jsonify({
            'success': result['success'],
            'keywords': result.get('keywords', []),
            'answer': result.get('answer', ''),
            'confidence': result.get('confidence', 0.0),
            'processing_time': result.get('processing_time', 0.0),
            'stages': result.get('stages', []),
            'relationships': result.get('relationships', []),
            'similar_cases': result.get('similar_cases', []),
            'error': result.get('error')
        })
        
    except Exception as e:
        logger.error(f"Keyword query error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/accuracy_test', methods=['POST'])
def run_enhanced_accuracy_test():
    """Run enhanced accuracy testing with confusion matrix"""
    try:
        data = request.get_json()
        num_queries = data.get('num_queries', 50)
        
        # Ensure system is initialized
        initialize_system()
        
        # Create enhanced test queries
        test_queries = medical_system.create_enhanced_test_queries(num_queries)
        
        # Run enhanced evaluation
        evaluation_results = medical_system.evaluate_enhanced_accuracy(test_queries)
        
        # Generate confusion matrix data for visualization
        confusion_matrix_data = evaluation_results.get('confusion_matrix', np.array([]))
        
        # Create confusion matrix plot
        if confusion_matrix_data.size > 0:
            import matplotlib.pyplot as plt
            import seaborn as sns
            
            plt.figure(figsize=(10, 8))
            sns.heatmap(confusion_matrix_data, annot=True, fmt='d', cmap='Blues')
            plt.title('Enhanced Medical Query Classification - Confusion Matrix')
            plt.xlabel('Predicted Category')
            plt.ylabel('Actual Category')
            plt.tight_layout()
            
            # Save plot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            plot_path = f"enhanced_confusion_matrix_{timestamp}.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            plt.close()
        else:
            plot_path = None
        
        return jsonify({
            'success': True,
            'overall_accuracy': evaluation_results['overall_accuracy'],
            'average_confidence': evaluation_results['average_confidence'],
            'high_confidence_accuracy': evaluation_results['high_confidence_accuracy'],
            'total_queries': evaluation_results['total_queries'],
            'confusion_matrix_plot': plot_path,
            'detailed_results': [
                {
                    'query_id': r.query_id,
                    'patient_id': r.patient_id,
                    'predicted_category': r.predicted_category,
                    'actual_category': r.actual_category,
                    'confidence_score': r.confidence_score,
                    'is_correct': r.is_correct
                } for r in evaluation_results['results']
            ]
        })
        
    except Exception as e:
        logger.error(f"Enhanced accuracy test error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/system_stats')
def get_enhanced_system_stats():
    """Get enhanced system statistics"""
    try:
        initialize_system()
        stats = medical_system.get_system_stats()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        logger.error(f"Enhanced stats error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/export_results')
def export_enhanced_results():
    """Export enhanced evaluation results"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"enhanced_medical_accuracy_results_{timestamp}.csv"
        
        # Export results
        if medical_system.evaluation_results:
            data = []
            for result in medical_system.evaluation_results:
                data.append({
                    'query_id': result.query_id,
                    'patient_id': result.patient_id,
                    'case_id': result.case_id,
                    'predicted_category': result.predicted_category,
                    'actual_category': result.actual_category,
                    'confidence_score': result.confidence_score,
                    'processing_time': result.processing_time,
                    'keywords_matched': ', '.join(result.keywords_matched),
                    'medical_entities_found': len(result.medical_entities_found),
                    'relationships_discovered': len(result.relationships_discovered),
                    'neo4j_paths': len(result.neo4j_paths),
                    'llm_stages': len(result.llm_analysis_stages),
                    'is_correct': result.is_correct
                })
            
            df = pd.DataFrame(data)
            df.to_csv(filename, index=False)
            logger.info(f"Enhanced results exported to: {filename}")
        
        return jsonify({
            'success': True,
            'filename': filename,
            'message': f'Enhanced results exported to {filename}'
        })
    except Exception as e:
        logger.error(f"Export error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/load_cases', methods=['POST'])
def load_enhanced_cases():
    """Load medical cases with Neo4j"""
    try:
        initialize_system()
        
        # Check if cases are already loaded
        stats = medical_system.get_system_stats()
        if stats['patient_cases_loaded'] > 0:
            return jsonify({
                'success': True,
                'message': f"Cases already loaded: {stats['patient_cases_loaded']} patient cases with Neo4j knowledge graph"
            })
        
        # Load cases
        if medical_system.load_1000_cases_with_neo4j():
            return jsonify({
                'success': True,
                'message': 'Successfully loaded 1000 medical cases with Neo4j knowledge graph'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to load cases'
            })
            
    except Exception as e:
        logger.error(f"Load cases error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/patient_list')
def get_patient_list():
    """Get list of available patient IDs"""
    try:
        initialize_system()
        
        patient_ids = list(medical_system.patient_cases.keys())
        
        return jsonify({
            'success': True,
            'patient_ids': patient_ids[:50],  # Limit to first 50 for display
            'total_patients': len(patient_ids)
        })
    except Exception as e:
        logger.error(f"Patient list error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/neo4j_status')
def get_neo4j_status():
    """Get Neo4j connection status"""
    try:
        initialize_system()
        
        neo4j_available = medical_system.neo4j_graph.driver is not None
        
        return jsonify({
            'success': True,
            'neo4j_available': neo4j_available,
            'message': 'Neo4j connected' if neo4j_available else 'Neo4j not available'
        })
    except Exception as e:
        logger.error(f"Neo4j status error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    print("🏥 Enhanced Robust Medical Query Web Interface")
    print("=" * 70)
    print("🌐 Starting enhanced web server...")
    print("📱 Access at: http://localhost:8083")
    print("🔍 Features:")
    print("   - Patient ID-based queries")
    print("   - Keyword-based queries with Neo4j")
    print("   - Multi-stage LLM analysis")
    print("   - Enhanced accuracy testing (80%+ target)")
    print("   - Confusion matrix visualization")
    print("   - 1000 medical cases with knowledge graph")
    
    # Initialize system
    initialize_system()
    
    app.run(host='0.0.0.0', port=8083, debug=True)
