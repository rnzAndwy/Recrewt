import numpy as np
import re
import requests
import pandas as pd
import os
from typing import Dict, List, Tuple
from collections import Counter
import json

class OllamaIntegration:
    """Ollama integration with model caching"""
    
    _instance = None
    _model_loaded = False
    
    def __new__(cls, base_url: str = "http://localhost:11434", model: str = "llama3.2"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2"):
        if not hasattr(self, 'initialized'):
            self.base_url = base_url
            self.model = model
            self.available = self._check_availability()
            if self.available and not OllamaIntegration._model_loaded:
                self._cache_model()
            self.initialized = True
    
    def _check_availability(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def _cache_model(self):
        """Preload model into memory to improve performance"""
        try:
            requests.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": "cache", "stream": False},
                timeout=10
            )
            OllamaIntegration._model_loaded = True
        except:
            pass
    
    def semantic_similarity(self, text1: str, text2: str) -> float:
        if not self.available:
            return 0.5
        
        try:
            emb1 = self._get_embedding(text1)
            emb2 = self._get_embedding(text2)
            
            if emb1 is not None and emb2 is not None:
                return float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2)))
        except:
            pass
        
        return 0.5
    
    def _get_embedding(self, text: str) -> np.ndarray:
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.model, "prompt": text},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return np.array(result.get('embedding', []))
        except:
            pass
        return None


class SemanticEmbedder:
    """Domain-aware embedding generator with skill importance"""
    
    def __init__(self):
        self.clusters = {
            'culinary': ['chef', 'cook', 'cooking', 'culinary', 'kitchen', 'food', 'dish', 'cuisine'],
            'hospitality': ['hospitality', 'hotel', 'restaurant', 'service', 'customer', 'guest'],
            'healthcare': ['nurse', 'nursing', 'healthcare', 'medical', 'patient', 'clinical', 'care'],
            'engineering': ['engineer', 'civil', 'structural', 'construction', 'building', 'design'],
            'technical': ['software', 'programming', 'developer', 'coding', 'algorithm', 'database'],
            'education': ['bachelor', 'degree', 'graduate', 'university', 'bs', 'vocational'],
            'experience': ['experience', 'years', 'expertise', 'skilled', 'proficient']
        }
        
        self.critical_indicators = ['required', 'must', 'essential', 'critical', 'mandatory', 'proficient']
        
    def tokenize(self, text: str) -> List[str]:
        text = text.lower()
        text = re.sub(r'bachelor\s+of\s+science', 'bachelor_science', text)
        text = re.sub(r'(\d+)\s*\+?\s*years?', r'\1_years', text)
        return re.findall(r'\w+', text)
    
    def extract_critical_skills(self, text: str) -> List[str]:
        """Extract skills marked as critical/required"""
        text_lower = text.lower()
        critical_skills = []
        
        for indicator in self.critical_indicators:
            if indicator in text_lower:
                for domain, keywords in self.clusters.items():
                    for kw in keywords:
                        if kw in text_lower:
                            critical_skills.append(kw)
        
        return list(set(critical_skills))
    
    def generate_embedding(self, text: str, dim: int = 512) -> np.ndarray:
        emb = np.zeros(dim)
        tokens = self.tokenize(text)
        
        if not tokens:
            return emb
        
        critical_skills = self.extract_critical_skills(text)
        
        domain_scores = {}
        for domain, keywords in self.clusters.items():
            matches = sum(1 for token in tokens if any(kw in token for kw in keywords))
            if any(kw in critical_skills for kw in keywords):
                matches *= 1.5
            domain_scores[domain] = matches
        
        for i, (domain, score) in enumerate(domain_scores.items()):
            if score > 0:
                base = (i * 30) % dim
                strength = min(score / 3.0, 1.0)
                emb[base:base+10] = strength
        
        token_counts = Counter(tokens)
        for i, (token, count) in enumerate(list(token_counts.items())[:30]):
            pos = (hash(token) % (dim - 100)) + 100
            weight = 1.3 if token in critical_skills else 1.0
            emb[pos] = min(count / len(tokens) * 5 * weight, 1.0)
        
        norm = np.linalg.norm(emb)
        return emb / norm if norm > 0 else emb


class EntityExtractor:
    """Extract key entities from text with hierarchy support"""
    
    def __init__(self):
        self.domains = {
            'culinary': [
                'chef', 'cook', 'cooking', 'culinary', 'kitchen', 'food preparation',
                'menu planning', 'pastry', 'baking', 'sous chef', 'line cook',
                'food safety', 'recipe development', 'plating', 'gastronomy'
            ],
            
            'hospitality': [
                'hospitality', 'hotel', 'restaurant', 'service', 'front desk',
                'guest services', 'concierge', 'housekeeping', 'banquet',
                'event planning', 'customer service', 'tourism', 'reservation'
            ],
            
            'healthcare': [
                'nurse', 'nursing', 'healthcare', 'medical', 'patient care',
                'clinical', 'diagnosis', 'treatment', 'EMR', 'EHR', 'physician',
                'pharmacy', 'therapy', 'hospital', 'medical records', 'bedside care'
            ],
            
            'engineering': [
                'civil engineering', 'construction', 'structural', 'mechanical',
                'electrical engineering', 'blueprint', 'CAD', 'AutoCAD', 'surveying',
                'project management', 'building codes', 'site management', 'infrastructure'
            ],
            
            'software': [
                'software', 'programming', 'developer', 'coding', 'javascript',
                'python', 'java', 'react', 'node.js', 'full stack', 'backend',
                'frontend', 'API', 'database', 'web development', 'mobile app',
                'git', 'agile', 'scrum', 'REST', 'microservices', 'docker'
            ],
            
            'data_science': [
                'pytorch', 'tensorflow', 'machine learning', 'statistics', 'model',
                'data analysis', 'data scientist', 'predictive modeling', 'AI',
                'deep learning', 'neural network', 'scikit-learn', 'pandas',
                'numpy', 'A/B testing', 'regression', 'classification', 'NLP',
                'computer vision', 'feature engineering', 'data mining'
            ],
            
            'devops': [
                'devops', 'CI/CD', 'kubernetes', 'docker', 'terraform', 'jenkins',
                'AWS', 'azure', 'GCP', 'cloud infrastructure', 'monitoring',
                'prometheus', 'grafana', 'infrastructure as code', 'automation',
                'bash', 'ansible', 'deployment', 'containerization', 'orchestration'
            ],
            
            'marketing': [
                'digital marketing', 'SEO', 'SEM', 'social media', 'content marketing',
                'google analytics', 'facebook ads', 'email marketing', 'campaign',
                'branding', 'market research', 'conversion optimization', 'PPC',
                'marketing automation', 'hubspot', 'mailchimp', 'ROI', 'lead generation'
            ],
            
            'product_management': [
                'product manager', 'product management', 'roadmap', 'product strategy',
                'user stories', 'backlog', 'sprint planning', 'stakeholder management',
                'product lifecycle', 'feature prioritization', 'requirements gathering',
                'product launch', 'jira', 'confluence', 'user research', 'metrics'
            ]
        }
        
        self.education_hierarchy = {
            'phd': 5,
            'doctorate': 5,
            'masters_degree': 4,
            'master': 4,
            'bachelor_science': 3,
            'bachelor_degree': 3,
            'associate': 2,
            'diploma': 2,
            'vocational': 1,
            'certificate': 1
        }
        
        self.education_patterns = [
            (r'phd|doctorate', 'phd'),
            (r'master(?:s)?', 'masters_degree'),
            (r'bachelor\s+(?:of\s+)?science', 'bachelor_science'),
            (r'bs\s+(?:in\s+)?', 'bachelor_science'),
            (r'bachelor.*degree', 'bachelor_degree'),
            (r'associate', 'associate'),
            (r'diploma', 'diploma'),
            (r'vocational', 'vocational'),
            (r'certificate', 'certificate')
        ]
        
        self.level_patterns = {
            'entry': ['entry', 'junior', 'associate', '0-2 years', 'graduate'],
            'mid': ['mid', 'intermediate', '3-5 years', 'experienced'],
            'senior': ['senior', 'lead', 'principal', '5+ years', '7+ years', 'expert']
        }
    
    def extract_years(self, text: str) -> int:
        matches = re.findall(r'(\d+)\s*\+?\s*years?', text, re.IGNORECASE)
        return max([int(m) for m in matches]) if matches else 0
    
    def extract_job_level(self, text: str) -> str:
        """Detect job seniority level"""
        text_lower = text.lower()
        
        for level, keywords in self.level_patterns.items():
            if any(kw in text_lower for kw in keywords):
                return level
        
        years = self.extract_years(text)
        if years <= 2:
            return 'entry'
        elif years <= 5:
            return 'mid'
        else:
            return 'senior'
    
    def extract_domains(self, text: str) -> List[str]:
        found = []
        text_lower = text.lower()
        
        for domain, keywords in self.domains.items():
            if any(kw in text_lower for kw in keywords):
                found.append(domain)
        
        return found
    
    def extract_education(self, text: str) -> List[str]:
        found = []
        text_lower = text.lower()
        
        for pattern, edu_type in self.education_patterns:
            if re.search(pattern, text_lower):
                found.append(edu_type)
        
        return list(set(found))
    
    def get_education_score(self, job_edu: List[str], cand_edu: List[str]) -> float:
        """Hierarchical education matching with soft boundaries"""
        if not job_edu:
            return 0.7 if cand_edu else 0.5
        
        if not cand_edu:
            return 0.3
        
        job_level = max([self.education_hierarchy.get(e, 0) for e in job_edu])
        cand_level = max([self.education_hierarchy.get(e, 0) for e in cand_edu])
        
        if cand_level >= job_level:
            return 1.0
        elif cand_level == job_level - 1:
            return 0.75
        elif cand_level == job_level - 2:
            return 0.5
        else:
            return 0.3


class Matcher:
    """Core matching engine with enhanced scoring"""
    
    def __init__(self):
        self.embedder = SemanticEmbedder()
        self.extractor = EntityExtractor()
        self.ollama = OllamaIntegration()
        
        self.base_weights = {
            'semantic': 0.35,
            'ollama': 0.15,
            'domain': 0.30,
            'education': 0.12,
            'experience': 0.08
        }
    
    def adapt_weights(self, job_level: str) -> Dict[str, float]:
        """Adjust weights based on job level"""
        weights = self.base_weights.copy()
        
        if job_level == 'entry':
            weights['education'] = 0.18
            weights['experience'] = 0.05
            weights['semantic'] = 0.32
        elif job_level == 'senior':
            weights['experience'] = 0.15
            weights['domain'] = 0.35
            weights['education'] = 0.08
            weights['semantic'] = 0.27
        
        if not self.ollama.available:
            weights['ollama'] = 0.0
            weights['semantic'] += 0.15
        
        return weights
    
    def calculate_skill_coverage(self, job: str, candidate: str) -> float:
        """Ratio of job skills found in candidate profile"""
        job_tokens = set(self.embedder.tokenize(job))
        cand_tokens = set(self.embedder.tokenize(candidate))
        
        if not job_tokens:
            return 0.5
        
        domain_keywords = set()
        for keywords in self.embedder.clusters.values():
            domain_keywords.update(keywords)
        
        job_domain_tokens = job_tokens & domain_keywords
        if not job_domain_tokens:
            job_domain_tokens = job_tokens
        
        matched = len(job_domain_tokens & cand_tokens)
        coverage = matched / len(job_domain_tokens)
        
        return min(coverage, 1.0)
    
    def detect_domain_mismatch(self, job_domains: List[str], cand_domains: List[str]) -> float:
        """Penalize clear mismatches"""
        if not job_domains or not cand_domains:
            return 0.0
        
        if not set(job_domains) & set(cand_domains):
            incompatible_pairs = [
                ({'culinary'}, {'healthcare', 'software'}),
                ({'healthcare'}, {'culinary', 'engineering'}),
                ({'software'}, {'culinary', 'hospitality'})
            ]
            
            job_set = set(job_domains)
            cand_set = set(cand_domains)
            
            for pair_a, pair_b in incompatible_pairs:
                if (job_set & pair_a) and (cand_set & pair_b):
                    return 0.4
                if (job_set & pair_b) and (cand_set & pair_a):
                    return 0.4
        
        return 0.0
    
    def score_experience(self, job_years: int, cand_years: int, job_level: str) -> float:
        """Enhanced experience scoring with overqualification cap"""
        if job_years == 0:
            return 0.7
        
        if cand_years >= job_years:
            base_score = 1.0
            
            if job_level != 'senior' and cand_years > job_years * 2:
                penalty = min((cand_years - job_years * 2) * 0.05, 0.3)
                base_score -= penalty
            
            return max(base_score, 0.7)
        else:
            ratio = cand_years / job_years
            
            if job_level == 'entry' and ratio >= 0.5:
                return 0.8
            elif ratio >= 0.7:
                return 0.85
            elif ratio >= 0.5:
                return 0.65
            else:
                return 0.4
    
    def match(self, job: str, candidate: str) -> Dict:
        job_level = self.extractor.extract_job_level(job)
        weights = self.adapt_weights(job_level)
        
        j_emb = self.embedder.generate_embedding(job)
        c_emb = self.embedder.generate_embedding(candidate)
        sem_score = float(np.dot(j_emb, c_emb))
        
        ollama_score = self.ollama.semantic_similarity(job, candidate) if self.ollama.available else 0.5
        
        job_domains = self.extractor.extract_domains(job)
        cand_domains = self.extractor.extract_domains(candidate)
        domain_overlap = len(set(job_domains) & set(cand_domains)) / max(len(job_domains), 1)
        mismatch_penalty = self.detect_domain_mismatch(job_domains, cand_domains)
        domain_score = max(domain_overlap - mismatch_penalty, 0.0)
        
        job_edu = self.extractor.extract_education(job)
        cand_edu = self.extractor.extract_education(candidate)
        edu_score = self.extractor.get_education_score(job_edu, cand_edu)
        
        job_years = self.extractor.extract_years(job)
        cand_years = self.extractor.extract_years(candidate)
        exp_score = self.score_experience(job_years, cand_years, job_level)
        
        coverage_score = self.calculate_skill_coverage(job, candidate)
        
        final_score = (
            weights['semantic'] * sem_score +
            weights['ollama'] * ollama_score +
            weights['domain'] * domain_score +
            weights['education'] * edu_score +
            weights['experience'] * exp_score
        )
        
        final_score = min(final_score * (1 + coverage_score * 0.1), 1.0)
        
        return {
            'score': final_score,
            'semantic': sem_score,
            'domain': domain_score,
            'education': edu_score,
            'experience': exp_score,
            'coverage': coverage_score,
            'job_level': job_level
        }
    
    def rank(self, job: str, candidates: List[Dict]) -> List[Dict]:
        results = []
        
        for c in candidates:
            match = self.match(job, c['profile'])
            results.append({
                'name': c['name'],
                'profile': c['profile'],
                'score': match['score'],
                'semantic': match['semantic'],
                'domain': match['domain'],
                'education': match['education'],
                'experience': match['experience'],
                'coverage': match['coverage'],
                'job_level': match['job_level']
            })
        
        return sorted(results, key=lambda x: x['score'], reverse=True)


class CSVDataManager:
    """Manage job and candidate data - HIDDEN from pywebview introspection"""
    
    JOBS_FILE = "jobs.csv"
    CANDIDATES_FILE = "candidates.csv"
    
    def __init__(self):
        """Initialize - store DataFrames in private dict to hide from pywebview"""
        self.__dict__['_data'] = {
            'jobs': pd.DataFrame(columns=['id', 'title', 'description']),
            'candidates': pd.DataFrame(columns=['id', 'name', 'profile'])
        }
    
    def _get_jobs_df(self):
        """Private accessor for jobs DataFrame"""
        return self.__dict__['_data']['jobs']
    
    def _get_candidates_df(self):
        """Private accessor for candidates DataFrame"""
        return self.__dict__['_data']['candidates']
    
    def _set_jobs_df(self, df):
        """Private setter for jobs DataFrame"""
        self.__dict__['_data']['jobs'] = df
    
    def _set_candidates_df(self, df):
        """Private setter for candidates DataFrame"""
        self.__dict__['_data']['candidates'] = df
    
    def _get_next_job_id(self) -> int:
        """Get next available job ID"""
        df = self._get_jobs_df()
        if not df.empty and 'id' in df.columns:
            return int(df['id'].max()) + 1
        
        if os.path.exists(self.JOBS_FILE):
            try:
                existing = pd.read_csv(self.JOBS_FILE)
                if not existing.empty and 'id' in existing.columns:
                    return int(existing['id'].max()) + 1
            except:
                pass
        return 1
    
    def _get_next_candidate_id(self) -> int:
        """Get next available candidate ID"""
        df = self._get_candidates_df()
        if not df.empty and 'id' in df.columns:
            return int(df['id'].max()) + 1
        
        if os.path.exists(self.CANDIDATES_FILE):
            try:
                existing = pd.read_csv(self.CANDIDATES_FILE)
                if not existing.empty and 'id' in existing.columns:
                    return int(existing['id'].max()) + 1
            except:
                pass
        return 1
    
    def add_job(self, title: str, description: str) -> Dict:
        """Add new job to memory"""
        try:
            new_id = self._get_next_job_id()
            new_row = pd.DataFrame([{
                'id': new_id,
                'title': str(title).strip(),
                'description': str(description).strip()
            }])
            df = self._get_jobs_df()
            self._set_jobs_df(pd.concat([df, new_row], ignore_index=True))
            return {'success': True, 'id': int(new_id)}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def add_candidate(self, name: str, profile: str) -> Dict:
        """Add new candidate to memory"""
        try:
            new_id = self._get_next_candidate_id()
            new_row = pd.DataFrame([{
                'id': new_id,
                'name': str(name).strip(),
                'profile': str(profile).strip()
            }])
            df = self._get_candidates_df()
            self._set_candidates_df(pd.concat([df, new_row], ignore_index=True))
            return {'success': True, 'id': int(new_id)}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ADD THIS METHOD - Missing in your code
    def update_candidate(self, cand_id: int, name: str = None, profile: str = None) -> Dict:
        """Update existing candidate"""
        try:
            cand_id = int(cand_id)
            df = self._get_candidates_df()
            
            if df.empty or cand_id not in df['id'].values:
                return {'success': False, 'error': 'Candidate not found'}
            
            if name is not None:
                df.loc[df['id'] == cand_id, 'name'] = str(name).strip()
            if profile is not None:
                df.loc[df['id'] == cand_id, 'profile'] = str(profile).strip()
            
            self._set_candidates_df(df)
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ADD THIS METHOD - Missing in your code
    def update_job(self, job_id: int, title: str = None, description: str = None) -> Dict:
        """Update existing job"""
        try:
            job_id = int(job_id)
            df = self._get_jobs_df()
            
            if df.empty or job_id not in df['id'].values:
                return {'success': False, 'error': 'Job not found'}
            
            if title is not None:
                df.loc[df['id'] == job_id, 'title'] = str(title).strip()
            if description is not None:
                df.loc[df['id'] == job_id, 'description'] = str(description).strip()
            
            self._set_jobs_df(df)
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def delete_candidate(self, cand_id: int) -> Dict:
        """Delete candidate and save immediately"""
        try:
            cand_id = int(cand_id)
            
            # Load from CSV
            if os.path.exists(self.CANDIDATES_FILE):
                try:
                    df = pd.read_csv(self.CANDIDATES_FILE)
                    self._set_candidates_df(df)
                except:
                    pass
            
            # Remove the candidate
            df = self._get_candidates_df()
            df = df[df['id'] != cand_id].reset_index(drop=True)
            self._set_candidates_df(df)
            
            # Save immediately
            df.to_csv(self.CANDIDATES_FILE, index=False)
            
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ADD THIS METHOD - Missing in your code
    def delete_job(self, job_id: int) -> Dict:
        """Delete job and save immediately"""
        try:
            job_id = int(job_id)
            
            # Load from CSV
            if os.path.exists(self.JOBS_FILE):
                try:
                    df = pd.read_csv(self.JOBS_FILE)
                    self._set_jobs_df(df)
                except:
                    pass
            
            # Remove the job
            df = self._get_jobs_df()
            df = df[df['id'] != job_id].reset_index(drop=True)
            self._set_jobs_df(df)
            
            # Save immediately
            df.to_csv(self.JOBS_FILE, index=False)
            
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def save_candidates(self) -> Dict:
        """Save all current candidates to CSV"""
        try:
            df = self._get_candidates_df()
            if df.empty:
                # If empty, create empty CSV
                pd.DataFrame(columns=['id', 'name', 'profile']).to_csv(self.CANDIDATES_FILE, index=False)
                return {'success': True, 'message': 'Saved empty candidates file'}
            
            # Save all candidates
            df.to_csv(self.CANDIDATES_FILE, index=False)
            
            return {'success': True, 'message': f'Saved {len(df)} candidates'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ADD THIS METHOD - Missing in your code
    def save_jobs(self) -> Dict:
        """Save all current jobs to CSV"""
        try:
            df = self._get_jobs_df()
            if df.empty:
                # If empty, create empty CSV
                pd.DataFrame(columns=['id', 'title', 'description']).to_csv(self.JOBS_FILE, index=False)
                return {'success': True, 'message': 'Saved empty jobs file'}
            
            # Save all jobs
            df.to_csv(self.JOBS_FILE, index=False)
            
            return {'success': True, 'message': f'Saved {len(df)} jobs'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_candidates(self) -> List[Dict]:
        """Get all candidates as list of dicts"""
        df = self._get_candidates_df()
        if df.empty:
            return []
        
        # Convert DataFrame to list of dicts properly
        result = []
        for _, row in df.iterrows():
            result.append({
                'id': int(row['id']) if pd.notna(row['id']) else 0,
                'name': str(row['name']) if pd.notna(row['name']) else '',
                'profile': str(row['profile']) if pd.notna(row['profile']) else ''
            })
        return result

    def get_jobs(self) -> List[Dict]:
        """Get all jobs as list of dicts"""
        df = self._get_jobs_df()
        if df.empty:
            return []
        
        # Convert DataFrame to list of dicts properly
        result = []
        for _, row in df.iterrows():
            result.append({
                'id': int(row['id']) if pd.notna(row['id']) else 0,
                'title': str(row['title']) if pd.notna(row['title']) else '',
                'description': str(row['description']) if pd.notna(row['description']) else ''
            })
        return result
    
    def load_from_csv(self) -> Dict:
        """Load data from CSV files"""
        try:
            # Load candidates
            if os.path.exists(self.CANDIDATES_FILE):
                try:
                    df = pd.read_csv(self.CANDIDATES_FILE)
                    self._set_candidates_df(df)
                except Exception as e:
                    print(f"Error loading candidates CSV: {e}")
                    self._set_candidates_df(pd.DataFrame(columns=['id', 'name', 'profile']))
            else:
                self._set_candidates_df(pd.DataFrame(columns=['id', 'name', 'profile']))
            
            # Load jobs
            if os.path.exists(self.JOBS_FILE):
                try:
                    df = pd.read_csv(self.JOBS_FILE)
                    self._set_jobs_df(df)
                except Exception as e:
                    print(f"Error loading jobs CSV: {e}")
                    self._set_jobs_df(pd.DataFrame(columns=['id', 'title', 'description']))
            else:
                self._set_jobs_df(pd.DataFrame(columns=['id', 'title', 'description']))
            
            return {
                'success': True,
                'candidates': len(self._get_candidates_df()),
                'jobs': len(self._get_jobs_df())
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def clear_candidates(self) -> Dict:
        """Clear candidates from memory"""
        try:
            self._set_candidates_df(pd.DataFrame(columns=['id', 'name', 'profile']))
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ADD THIS METHOD - Missing in your code
    def clear_jobs(self) -> Dict:
        """Clear jobs from memory"""
        try:
            self._set_jobs_df(pd.DataFrame(columns=['id', 'title', 'description']))
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}


def get_recommendations(job_description: str, candidates_data: List[Dict]) -> List[Dict]:
    """Main API function for getting recommendations - limited to top 5 results"""
    try:
        matcher = Matcher()
        results = matcher.rank(job_description, candidates_data)
        return results[:5]  # Limit to top 5 recommendations
    except Exception as e:
        print(f"Error in get_recommendations: {e}")
        return []