"""
Feature Extraction Module
Extracts structured features from Job Descriptions and Resumes
"""

import re
from typing import List, Dict, Set
from src.models import ExtractedFeatures


class FeatureExtractor:
    """
    Extracts structured features from raw text using:
    - Regex patterns
    - NLP chunking
    - Keyword grouping
    - Semantic clustering
    """

    def __init__(self):
        self.skill_keywords = self._load_skill_keywords()
        self.tool_keywords = self._load_tool_keywords()
        self.domain_keywords = self._load_domain_keywords()
        self.role_keywords = self._load_role_keywords()
        self.certification_patterns = self._load_certification_patterns()

    def extract(self, text: str, doc_type: str = "resume") -> ExtractedFeatures:
        """
        Extract features from text

        Args:
            text: Raw JD or Resume text
            doc_type: "resume" or "jd"

        Returns:
            ExtractedFeatures object
        """
        text_lower = text.lower()

        return ExtractedFeatures(
            summary=self._extract_summary(text, doc_type),
            experience_years=self._extract_experience(text),
            skills=self._extract_skills(text_lower),
            tools=self._extract_tools(text_lower),
            responsibilities=self._extract_responsibilities(text, doc_type),
            certifications=self._extract_certifications(text),
            domain=self._extract_domain(text_lower),
            role_type=self._extract_role_type(text_lower)
        )

    def _extract_summary(self, text: str, doc_type: str) -> str:
        """Extract job/profile summary"""
        lines = text.split('\n')
        summary_lines = []

        # Look for summary section
        in_summary = False
        summary_markers = [
            'summary', 'objective', 'profile', 'about',
            'job description', 'overview', 'introduction'
        ]

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check if we're entering a summary section
            if any(marker in line_lower for marker in summary_markers):
                in_summary = True
                continue

            # Stop at next section
            if in_summary and line_lower and line.strip() and (
                line_lower.startswith('experience') or
                line_lower.startswith('education') or
                line_lower.startswith('skills') or
                line_lower.startswith('requirements') or
                line_lower.startswith('responsibilities')
            ):
                break

            if in_summary and line.strip():
                summary_lines.append(line.strip())

        # If no explicit summary found, take first meaningful paragraph
        if not summary_lines:
            for line in lines[:10]:
                if len(line.strip()) > 50:
                    summary_lines.append(line.strip())
                    if len(' '.join(summary_lines)) > 200:
                        break

        return ' '.join(summary_lines)[:500]

    def _extract_experience(self, text: str) -> str:
        """Extract years of experience"""
        # Pattern 1: X years, X+ years, X-Y years
        patterns = [
            r'(\d+)\+?\s*(?:to|\-|–)?\s*(\d+)?\s*years?\s+(?:of\s+)?experience',
            r'experience\s*:?\s*(\d+)\+?\s*(?:to|\-|–)?\s*(\d+)?\s*years?',
            r'(\d+)\+?\s*years?',
        ]

        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                groups = match.groups()
                if len(groups) >= 2 and groups[1]:
                    return f"{groups[0]}-{groups[1]} years"
                return f"{groups[0]}+ years"

        return "Not specified"

    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical skills"""
        found_skills = set()

        # Method 1: Look for skills section
        skills_section = self._extract_section(text, ['skills', 'technical skills', 'core competencies'])

        # Method 2: Pattern matching
        for skill_category, keywords in self.skill_keywords.items():
            for keyword in keywords:
                # Look for whole word matches
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                if re.search(pattern, text):
                    found_skills.add(keyword)

        # Method 3: Extract from skills section specifically
        if skills_section:
            # Split by common delimiters
            skill_items = re.split(r'[,;|\n•·]', skills_section)
            for item in skill_items:
                item = item.strip().strip('-').strip('*').strip()
                if item and len(item.split()) <= 4 and len(item) > 2:
                    found_skills.add(item.title())

        return sorted(list(found_skills))[:30]  # Limit to top 30

    def _extract_tools(self, text: str) -> List[str]:
        """Extract tools and technologies"""
        found_tools = set()

        for tool_category, keywords in self.tool_keywords.items():
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                if re.search(pattern, text):
                    found_tools.add(keyword)

        return sorted(list(found_tools))

    def _extract_responsibilities(self, text: str, doc_type: str) -> List[str]:
        """Extract job responsibilities or achievements"""
        responsibilities = []

        # Look for responsibilities section
        section_markers = [
            'responsibilities', 'duties', 'role',
            'achievements', 'what you will do', 'requirements'
        ]

        section_text = self._extract_section(text.lower(), section_markers)

        if section_text:
            # Split by bullet points or newlines
            lines = section_text.split('\n')
            for line in lines:
                line = line.strip().strip('-').strip('•').strip('*').strip()
                # Filter for meaningful responsibility statements
                if len(line) > 20 and len(line.split()) >= 3:
                    responsibilities.append(line[:200])

        return responsibilities[:15]  # Limit to 15 responsibilities

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications"""
        certifications = set()

        # Look for certification patterns
        for pattern in self.certification_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                cert = match.group(0).strip()
                if len(cert) > 2:
                    certifications.add(cert)

        # Look in certifications section
        cert_section = self._extract_section(
            text.lower(),
            ['certifications', 'licenses', 'credentials']
        )

        if cert_section:
            lines = cert_section.split('\n')
            for line in lines:
                line = line.strip().strip('-').strip('•').strip('*').strip()
                if line and len(line) > 3 and len(line) < 100:
                    certifications.add(line)

        return sorted(list(certifications))[:10]

    def _extract_domain(self, text: str) -> str:
        """Extract industry domain"""
        domain_scores = {}

        for domain, keywords in self.domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text)
            if score > 0:
                domain_scores[domain] = score

        if domain_scores:
            return max(domain_scores, key=domain_scores.get)
        return "General"

    def _extract_role_type(self, text: str) -> str:
        """Extract role type"""
        role_scores = {}

        for role, keywords in self.role_keywords.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text)
            if score > 0:
                role_scores[role] = score

        if role_scores:
            return max(role_scores, key=role_scores.get)
        return "General"

    def _extract_section(self, text: str, markers: List[str]) -> str:
        """Extract a specific section from text"""
        lines = text.split('\n')
        section_lines = []
        in_section = False

        for line in lines:
            line_lower = line.lower().strip()

            # Check if we're entering the target section
            if any(marker in line_lower for marker in markers):
                in_section = True
                continue

            # Stop at next major section
            if in_section and line_lower and (
                line_lower.startswith('education') or
                line_lower.startswith('experience') or
                line_lower.startswith('projects') or
                line_lower.startswith('summary')
            ):
                # Only stop if this line doesn't contain our markers
                if not any(marker in line_lower for marker in markers):
                    break

            if in_section and line.strip():
                section_lines.append(line.strip())

        return '\n'.join(section_lines)

    def _load_skill_keywords(self) -> Dict[str, List[str]]:
        """Load programming and technical skill keywords"""
        return {
            'programming_languages': [
                'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
                'Ruby', 'PHP', 'Swift', 'Kotlin', 'Scala', 'R', 'MATLAB', 'Perl',
                'Shell', 'Bash', 'PowerShell', 'SQL', 'HTML', 'CSS'
            ],
            'frameworks': [
                'React', 'Angular', 'Vue.js', 'Node.js', 'Express', 'Django', 'Flask',
                'FastAPI', 'Spring', 'Spring Boot', '.NET', 'ASP.NET', 'Laravel',
                'Rails', 'Next.js', 'Nuxt.js', 'Svelte', 'jQuery', 'Bootstrap',
                'TensorFlow', 'PyTorch', 'Keras', 'scikit-learn', 'Pandas', 'NumPy'
            ],
            'databases': [
                'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Cassandra', 'DynamoDB',
                'Oracle', 'SQL Server', 'SQLite', 'Elasticsearch', 'Neo4j',
                'MariaDB', 'CouchDB', 'Firebase'
            ],
            'cloud_devops': [
                'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Jenkins', 'CI/CD',
                'Terraform', 'Ansible', 'Git', 'GitHub', 'GitLab', 'Bitbucket',
                'Linux', 'Unix', 'Nginx', 'Apache'
            ],
            'data_ai': [
                'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
                'Data Analysis', 'Data Science', 'Big Data', 'Hadoop', 'Spark',
                'ETL', 'Data Warehousing', 'Business Intelligence', 'Tableau',
                'Power BI', 'Apache Kafka', 'Airflow'
            ],
            'methodologies': [
                'Agile', 'Scrum', 'Kanban', 'DevOps', 'TDD', 'BDD', 'Microservices',
                'REST API', 'GraphQL', 'SOAP', 'Serverless', 'Event-Driven'
            ]
        }

    def _load_tool_keywords(self) -> Dict[str, List[str]]:
        """Load tools and technologies"""
        return {
            'development_tools': [
                'VS Code', 'IntelliJ', 'PyCharm', 'Eclipse', 'Visual Studio',
                'Sublime Text', 'Vim', 'Emacs', 'Jupyter', 'Postman', 'Swagger'
            ],
            'version_control': [
                'Git', 'GitHub', 'GitLab', 'Bitbucket', 'SVN', 'Mercurial'
            ],
            'project_management': [
                'Jira', 'Confluence', 'Trello', 'Asana', 'Monday.com', 'Slack',
                'Microsoft Teams', 'Notion'
            ],
            'testing': [
                'Jest', 'Mocha', 'Chai', 'Pytest', 'JUnit', 'TestNG', 'Selenium',
                'Cypress', 'Cucumber', 'Postman'
            ],
            'monitoring': [
                'Prometheus', 'Grafana', 'Datadog', 'New Relic', 'Splunk',
                'ELK Stack', 'CloudWatch'
            ]
        }

    def _load_domain_keywords(self) -> Dict[str, List[str]]:
        """Load domain/industry keywords"""
        return {
            'fintech': [
                'fintech', 'banking', 'finance', 'payment', 'trading', 'blockchain',
                'cryptocurrency', 'investment', 'lending', 'insurance', 'financial services'
            ],
            'healthtech': [
                'healthcare', 'medical', 'health', 'telemedicine', 'patient',
                'clinical', 'hospital', 'pharma', 'biotech', 'wellness'
            ],
            'ecommerce': [
                'ecommerce', 'e-commerce', 'retail', 'marketplace', 'shopping',
                'cart', 'checkout', 'inventory', 'logistics', 'fulfillment'
            ],
            'saas': [
                'saas', 'software as a service', 'b2b', 'b2c', 'subscription',
                'cloud software', 'enterprise software'
            ],
            'edtech': [
                'education', 'learning', 'edtech', 'e-learning', 'lms',
                'student', 'course', 'training', 'academic'
            ],
            'gaming': [
                'gaming', 'game', 'unity', 'unreal', 'mobile games',
                'console', 'multiplayer', 'esports'
            ],
            'social_media': [
                'social media', 'social network', 'content', 'community',
                'messaging', 'chat', 'feeds'
            ]
        }

    def _load_role_keywords(self) -> Dict[str, List[str]]:
        """Load role type keywords"""
        return {
            'Backend': [
                'backend', 'server-side', 'api', 'microservices', 'database',
                'server', 'backend developer', 'backend engineer'
            ],
            'Frontend': [
                'frontend', 'front-end', 'ui', 'client-side', 'react', 'angular',
                'vue', 'css', 'html', 'frontend developer', 'frontend engineer'
            ],
            'Full-stack': [
                'full-stack', 'fullstack', 'full stack', 'end-to-end',
                'frontend and backend'
            ],
            'Data': [
                'data scientist', 'data engineer', 'data analyst', 'ml engineer',
                'machine learning', 'data science', 'analytics', 'big data'
            ],
            'DevOps': [
                'devops', 'sre', 'site reliability', 'infrastructure',
                'cloud engineer', 'platform engineer', 'ci/cd'
            ],
            'Mobile': [
                'mobile', 'android', 'ios', 'react native', 'flutter',
                'mobile developer', 'mobile engineer'
            ],
            'QA': [
                'qa', 'quality assurance', 'test engineer', 'sdet',
                'automation tester', 'manual testing'
            ]
        }

    def _load_certification_patterns(self) -> List[str]:
        """Load regex patterns for certifications"""
        return [
            r'AWS\s+Certified\s+\w+',
            r'Azure\s+\w+\s+Certified',
            r'Google\s+Cloud\s+\w+',
            r'PMP',
            r'Scrum\s+Master',
            r'CISSP',
            r'CompTIA\s+\w+',
            r'Certified\s+\w+\s+\w+',
            r'\w+\s+Certification',
        ]

