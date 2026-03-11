import webview
import os
import sys
import logging
from backend import CSVDataManager, get_recommendations

class Api:
    def __init__(self):
        self.csv_manager = CSVDataManager()
        self._initialized = False
    
    def init_csv_manager(self):
        """Initialize CSV manager - called from frontend"""
        if not self._initialized:
            try:
                result = self.csv_manager.load_from_csv()
                self._initialized = True
                return {'success': True, 'data': result}
            except Exception as e:
                return {'success': False, 'error': str(e)}
        return {'success': True, 'message': 'Already initialized'}
    
    def get_candidates(self):
        """Get all candidates"""
        try:
            return self.csv_manager.get_candidates()
        except Exception as e:
            logging.error(f"Error in get_candidates: {e}", exc_info=True)
            return []
    
    def get_jobs(self):
        """Get all jobs"""
        try:
            return self.csv_manager.get_jobs()
        except Exception as e:
            logging.error(f"Error in get_jobs: {e}", exc_info=True)
            return []
    
    def add_candidate(self, name, profile):
        """Add a candidate"""
        try:
            return self.csv_manager.add_candidate(name, profile)
        except Exception as e:
            logging.error(f"Error in add_candidate: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def add_job(self, title, description):
        """Add a job"""
        try:
            return self.csv_manager.add_job(title, description)
        except Exception as e:
            logging.error(f"Error in add_job: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def update_candidate(self, cand_id, name=None, profile=None):
        """Update a candidate"""
        try:
            return self.csv_manager.update_candidate(cand_id, name, profile)
        except Exception as e:
            logging.error(f"Error in update_candidate: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def update_job(self, job_id, title=None, description=None):
        """Update a job"""
        try:
            return self.csv_manager.update_job(job_id, title, description)
        except Exception as e:
            logging.error(f"Error in update_job: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def delete_candidate(self, cand_id):
        """Delete a candidate"""
        try:
            return self.csv_manager.delete_candidate(cand_id)
        except Exception as e:
            logging.error(f"Error in delete_candidate: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def delete_job(self, job_id):
        """Delete a job"""
        try:
            return self.csv_manager.delete_job(job_id)
        except Exception as e:
            logging.error(f"Error in delete_job: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def save_candidates(self):
        """Save candidates to CSV"""
        try:
            return self.csv_manager.save_candidates()
        except Exception as e:
            logging.error(f"Error in save_candidates: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def save_jobs(self):
        """Save jobs to CSV"""
        try:
            return self.csv_manager.save_jobs()
        except Exception as e:
            logging.error(f"Error in save_jobs: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def load_from_csv(self):
        """Load data from CSV"""
        try:
            return self.csv_manager.load_from_csv()
        except Exception as e:
            logging.error(f"Error in load_from_csv: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def clear_candidates(self):
        """Clear all candidates"""
        try:
            return self.csv_manager.clear_candidates()
        except Exception as e:
            logging.error(f"Error in clear_candidates: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def get_recommendations(self, job_description, candidates_data):
        """Get candidate recommendations"""
        try:
            logging.info(f"get_recommendations called with {len(candidates_data)} candidates")
            results = get_recommendations(job_description, candidates_data)
            logging.info(f"Returning {len(results)} results")
            return results
        except Exception as e:
            logging.error(f"Error in get_recommendations: {e}", exc_info=True)
            return []
    
    def log_debug(self, message):
        """Log debug messages from frontend"""
        logging.info(f"[FRONTEND] {message}")
        return {'success': True}


def main():
    # Set up logging to both file and console
    log_file = 'recrewt_debug.log'
    
    # For packaged apps, put log in user directory
    if getattr(sys, 'frozen', False):
        import tempfile
        log_dir = tempfile.gettempdir()
        log_file = os.path.join(log_dir, 'recrewt_debug.log')
    
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("Application starting...")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Frozen: {getattr(sys, 'frozen', False)}")
    logger.info(f"Log file: {log_file}")
    
    # Determine base path
    if getattr(sys, 'frozen', False):
        # Running as packaged app
        base_path = sys._MEIPASS
        logger.info(f"Running as packaged app, base path: {base_path}")
    else:
        # Running as script
        base_path = os.path.dirname(os.path.abspath(__file__))
        logger.info(f"Running as script, base path: {base_path}")
    
    # Find index.html
    index_path = os.path.join(base_path, 'index.html')
    logger.info(f"Looking for index.html at: {index_path}")
    
    if not os.path.exists(index_path):
        logger.error(f"ERROR: index.html not found at {index_path}")
        logger.info(f"Files in base_path: {os.listdir(base_path) if os.path.exists(base_path) else 'N/A'}")
        
        # Try alternate locations
        alternate_paths = [
            os.path.join(base_path, 'html', 'index.html'),
            os.path.join(base_path, 'ui', 'index.html'),
            os.path.join(os.path.dirname(base_path), 'index.html')
        ]
        
        for alt_path in alternate_paths:
            logger.info(f"Trying alternate path: {alt_path}")
            if os.path.exists(alt_path):
                index_path = alt_path
                logger.info(f"Found index.html at: {index_path}")
                break
        else:
            logger.error("Could not find index.html in any location!")
            return
    
    # Create API instance
    logger.info("Creating API instance...")
    api = Api()
    logger.info("API object created successfully")
    
    # Load data on startup (optional, can also be done by frontend)
    try:
        logger.info("Loading initial CSV data...")
        result = api.load_from_csv()
        logger.info(f"CSV load result: {result}")
    except Exception as e:
        logger.error(f"Could not load CSV data: {e}", exc_info=True)
    
    # Create window
    logger.info("Creating webview window...")
    window = webview.create_window(
        'Recrewt - Candidate Matching System',
        index_path,
        js_api=api,
        width=1400,
        height=900,
        resizable=True,
        fullscreen=False,
        min_size=(1000, 700)
    )
    
    logger.info("Window created successfully")
    logger.info("Starting webview...")
    
    # For packaged apps, disable debug mode
    # For development, you can temporarily enable it
    debug_mode = not getattr(sys, 'frozen', False)
    logger.info(f"Debug mode: {debug_mode}")
    
    webview.start(debug=debug_mode)
    
    logger.info("Application closed")


if __name__ == '__main__':
    main()