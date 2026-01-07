import os
from flask import Flask, request, jsonify
from resp import arxiv, semantic_scholar, acm, google_scholar
import pandas as pd
import traceback

app = Flask(__name__)

def dataframe_to_list(df):
    """Convert pandas DataFrame to list of dictionaries, handling NaN values."""
    if isinstance(df, pd.DataFrame):
        # Convert NaN to None (null in JSON)
        return df.where(pd.notnull(df), None).to_dict(orient='records')
    if isinstance(df, list):
        return df
    return []

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "resp-search-api"})

@app.route('/search', methods=['POST'])
def search_papers():
    """
    Search endpoint.
    Expects JSON body:
    {
        "query": "search term",
        "source": "arxiv" | "semantic_scholar" | "acm" | "google_scholar" | "all",
        "limit": 10,
        ... other filters like min_year, max_year
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        query = data.get('query')
        if not query:
            return jsonify({"error": "Query parameter is required"}), 400
            
        source = data.get('source', 'all').lower()
        limit = int(data.get('limit', 5))
        min_year = data.get('min_year')
        max_year = data.get('max_year')
        
        results = {}
        
        # --- Arxiv ---
        if source in ['all', 'arxiv']:
            try:
                # Arxiv supports max_results
                papers = arxiv.search_papers(query, max_results=limit)
                results['arxiv'] = dataframe_to_list(papers)
            except Exception as e:
                print(f"Arxiv error: {e}")
                results['arxiv'] = {"error": str(e)}

        # --- Semantic Scholar ---
        if source in ['all', 'semantic_scholar', 'semantic']:
            try:
                # Semantic Scholar supports max_results, min_year, max_year
                kwargs = {'max_results': limit}
                if min_year: kwargs['min_year'] = int(min_year)
                if max_year: kwargs['max_year'] = int(max_year)
                
                papers = semantic_scholar.search_papers(query, **kwargs)
                results['semantic_scholar'] = dataframe_to_list(papers)
            except Exception as e:
                print(f"Semantic Scholar error: {e}")
                results['semantic_scholar'] = {"error": str(e)}

        # --- ACM Digital Library ---
        if source in ['all', 'acm']:
            try:
                # ACM supports max_results. Example 7 in context shows date filtering in class usage but let's check wrapper
                # Ideally, we stick to the simple wrapper shown in Example 3 unless we know better
                papers = acm.search_papers(query, max_results=limit)
                # Filtering by year manually if the wrapper doesn't pass it through, 
                # but let's rely on basic search first as shown in Example 3.
                results['acm'] = dataframe_to_list(papers)
            except Exception as e:
                print(f"ACM error: {e}")
                results['acm'] = {"error": str(e)}

        # --- Google Scholar ---
        if source in ['all', 'google_scholar', 'google']:
            try:
                api_key = os.environ.get("SERPAPI_KEY")
                if not api_key:
                    results['google_scholar'] = {"error": "SERPAPI_KEY not set in environment"}
                else:
                    google_scholar.set_api_key(api_key)
                    # Note: google_scholar uses num_results instead of max_results in Example 4
                    papers = google_scholar.search_papers(query, num_results=limit)
                    results['google_scholar'] = dataframe_to_list(papers)
            except Exception as e:
                print(f"Google Scholar error: {e}")
                results['google_scholar'] = {"error": str(e)}

        return jsonify({
            "query": query,
            "results": results,
            "count": sum(len(r) for r in results.values() if isinstance(r, list))
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    debug = os.environ.get('DEBUG', 'false').lower() == 'true'
    app.run(host=host, port=port, debug=debug)
