import webview
import os
from backend import CSVDataManager, get_recommendations

class Api:
    def __init__(self):
        self.csv_manager = CSVDataManager()
    
    def init_csv_manager(self):
        return {'success': True}
    
    def get_candidates(self):
        return self.csv_manager.get_candidates()
    
    def get_jobs(self):
        return self.csv_manager.get_jobs()
    
    def add_candidate(self, name, profile):
        return self.csv_manager.add_candidate(name, profile)
    
    def add_job(self, title, description):
        return self.csv_manager.add_job(title, description)
    
    def update_candidate(self, cand_id, name=None, profile=None):
        return self.csv_manager.update_candidate(cand_id, name, profile)
    
    def update_job(self, job_id, title=None, description=None):
        return self.csv_manager.update_job(job_id, title, description)
    
    def delete_candidate(self, cand_id):
        return self.csv_manager.delete_candidate(cand_id)
    
    def delete_job(self, job_id):
        return self.csv_manager.delete_job(job_id)
    
    def save_candidates(self):
        return self.csv_manager.save_candidates()
    
    def save_jobs(self):
        return self.csv_manager.save_jobs()
    
    def load_from_csv(self):
        return self.csv_manager.load_from_csv()
    
    def clear_candidates(self):
        return self.csv_manager.clear_candidates()
    
    def get_recommendations(self, job_description, candidates_data):
        return get_recommendations(job_description, candidates_data)


def main():
    # Get the directory where the script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    index_path = os.path.join(script_dir, 'index.html')
    
    api = Api()
    
    # Create window without developer tools
    window = webview.create_window(
        'Recrewt',
        index_path,
        js_api=api,
        width=1400,
        height=900,
        resizable=True,
        fullscreen=False,
        min_size=(1000, 700)
    )
    
    # Start webview without debug mode
    webview.start(debug=False)


if __name__ == '__main__':
    main()