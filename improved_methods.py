import re
import unicodedata
from typing import List, Tuple, Dict
from difflib import SequenceMatcher


class ImprovedDeDuplication:
    """
    Collection of improved methods for identifying duplicate developers
    """
    
    @staticmethod
    def remove_accents(text: str) -> str:
        """Remove accents from unicode string"""
        nfkd_form = unicodedata.normalize('NFKD', text)
        return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])
    
    @staticmethod
    def jaro_winkler_similarity(s1: str, s2: str, scaling: float = 0.1) -> float:
        """
        Calculate Jaro-Winkler similarity
        More accurate than Levenshtein for names
        """
        if not s1 or not s2:
            return 1.0 if s1 == s2 else 0.0
        
        # Get Jaro similarity first
        s1_len = len(s1)
        s2_len = len(s2)
        
        if s1_len == 0 and s2_len == 0:
            return 1.0
        
        match_distance = max(s1_len, s2_len) // 2 - 1
        if match_distance < 0:
            match_distance = 0
        
        s1_matches = [False] * s1_len
        s2_matches = [False] * s2_len
        
        matches = 0
        transpositions = 0
        
        for i in range(s1_len):
            start = max(0, i - match_distance)
            end = min(i + match_distance + 1, s2_len)
            
            for j in range(start, end):
                if s2_matches[j] or s1[i] != s2[j]:
                    continue
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break
        
        if matches == 0:
            return 0.0
        
        k = 0
        for i in range(s1_len):
            if not s1_matches[i]:
                continue
            while not s2_matches[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1
        
        jaro = (matches / s1_len + matches / s2_len + 
                (matches - transpositions / 2) / matches) / 3.0
        
        # Get Jaro-Winkler similarity
        prefix = 0
        for i in range(min(len(s1), len(s2))):
            if s1[i] == s2[i]:
                prefix += 1
            else:
                break
        
        prefix = min(4, prefix)
        jaro_winkler = jaro + prefix * scaling * (1 - jaro)
        
        return jaro_winkler
    
    @staticmethod
    def extract_name_components(name: str) -> Dict:
        """
        Extract components from a name
        Handles various formats (FirstName LastName, Last, First, etc.)
        """
        name = ImprovedDeDuplication.remove_accents(name).lower().strip()
        name = ' '.join(name.split())  # Normalize whitespace
        
        parts = name.split()
        
        return {
            'full': name,
            'parts': parts,
            'first': parts[0] if len(parts) > 0 else '',
            'last': parts[-1] if len(parts) > 1 else '',
            'middle': ' '.join(parts[1:-1]) if len(parts) > 2 else '',
            'initials': ''.join([p[0] for p in parts if p])
        }
    
    @staticmethod
    def extract_email_components(email: str) -> Dict:
        """Extract components from email"""
        email = email.lower().strip()
        
        if '@' not in email:
            return {'full': email, 'prefix': email, 'domain': ''}
        
        prefix, domain = email.rsplit('@', 1)
        
        # Try to parse name parts from prefix
        # Common patterns: firstname.lastname, firstnamelastname, f.lastname, etc.
        components = {
            'full': email,
            'prefix': prefix,
            'domain': domain
        }
        
        # Split by common delimiters
        parts = re.split(r'[._\-]', prefix)
        components['parts'] = [p for p in parts if p]
        
        return components
    
    @staticmethod
    def method_enhanced_bird(developers: List[Tuple[str, str]], 
                            threshold: float = 0.8) -> List[Dict]:
        """
        Enhanced Bird heuristic using Jaro-Winkler similarity
        and additional name-based checks
        """
        duplicates = []
        seen_pairs = set()
        unique_devs = list(set(developers))
        
        for i, dev1 in enumerate(unique_devs):
            for dev2 in unique_devs[i+1:]:
                pair_key = tuple(sorted([dev1, dev2]))
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)
                
                name1, email1 = dev1
                name2, email2 = dev2
                
                components1_name = ImprovedDeDuplication.extract_name_components(name1)
                components2_name = ImprovedDeDuplication.extract_name_components(name2)
                components1_email = ImprovedDeDuplication.extract_email_components(email1)
                components2_email = ImprovedDeDuplication.extract_email_components(email2)
                
                matched_conditions = []
                scores = {}
                
                # Condition 1: Jaro-Winkler on full names
                jw_name = ImprovedDeDuplication.jaro_winkler_similarity(
                    components1_name['full'], components2_name['full'])
                scores['jw_name'] = jw_name
                if jw_name >= threshold:
                    matched_conditions.append('jw_name')
                
                # Condition 2: Email prefix similarity
                jw_email = ImprovedDeDuplication.jaro_winkler_similarity(
                    components1_email['prefix'], components2_email['prefix'])
                scores['jw_email'] = jw_email
                if jw_email >= threshold:
                    matched_conditions.append('jw_email')
                
                # Condition 3: First and last name match
                first_match = ImprovedDeDuplication.jaro_winkler_similarity(
                    components1_name['first'], components2_name['first']) >= threshold
                last_match = ImprovedDeDuplication.jaro_winkler_similarity(
                    components1_name['last'], components2_name['last']) >= threshold
                scores['first_match'] = first_match
                scores['last_match'] = last_match
                if first_match and last_match:
                    matched_conditions.append('name_parts')
                
                # Condition 4: Domain match + name similarity
                domain_match = components1_email['domain'] == components2_email['domain']
                scores['domain_match'] = domain_match
                if domain_match and len(matched_conditions) > 0:
                    matched_conditions.append('domain_match')
                
                # Condition 5: Email parts contain name initials
                initials1 = components1_name['initials']
                initials2 = components2_name['initials']
                email_parts1 = components1_email['parts']
                email_parts2 = components2_email['parts']
                
                initials_in_email = False
                for ep in email_parts1:
                    if ep and initials2 and ep[0] == initials2[0]:
                        initials_in_email = True
                for ep in email_parts2:
                    if ep and initials1 and ep[0] == initials1[0]:
                        initials_in_email = True
                
                scores['initials_in_email'] = initials_in_email
                if initials_in_email:
                    matched_conditions.append('initials_in_email')
                
                if matched_conditions:
                    duplicates.append({
                        'developer1': {'name': name1, 'email': email1},
                        'developer2': {'name': name2, 'email': email2},
                        'method': 'enhanced_bird',
                        'matched_conditions': matched_conditions,
                        'scores': scores,
                        'is_true_positive': None,
                        'notes': ''
                    })
        
        return duplicates
    
    @staticmethod
    def method_fuzzy_phonetic(developers: List[Tuple[str, str]],
                             threshold: float = 0.85) -> List[Dict]:
        """
        Fuzzy matching with phonetic encoding
        Uses sequence matching for robustness
        """
        duplicates = []
        seen_pairs = set()
        unique_devs = list(set(developers))
        
        for i, dev1 in enumerate(unique_devs):
            for dev2 in unique_devs[i+1:]:
                pair_key = tuple(sorted([dev1, dev2]))
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)
                
                name1, email1 = dev1
                name2, email2 = dev2
                
                # Use SequenceMatcher for fuzzy comparison
                name_ratio = SequenceMatcher(None, name1.lower(), name2.lower()).ratio()
                email_ratio = SequenceMatcher(None, email1.lower(), email2.lower()).ratio()
                
                # Combine scores
                combined_score = (name_ratio * 0.6 + email_ratio * 0.4)
                
                if combined_score >= threshold:
                    duplicates.append({
                        'developer1': {'name': name1, 'email': email1},
                        'developer2': {'name': name2, 'email': email2},
                        'method': 'fuzzy_phonetic',
                        'name_similarity': name_ratio,
                        'email_similarity': email_ratio,
                        'combined_score': combined_score,
                        'is_true_positive': None,
                        'notes': ''
                    })
        
        return duplicates


if __name__ == '__main__':
    # Example usage
    test_pairs = [
        ('John Smith', 'john.smith@example.com'),
        ('John Smith', 'j.smith@example.com'),
        ('J. Smith', 'john.smith@example.com'),
    ]
    
    print("Testing improved methods...")
    results = ImprovedDeDuplication.method_enhanced_bird(test_pairs)
    print(f"Enhanced Bird found {len(results)} duplicates")
    for r in results:
        print(f"  {r['developer1']['name']} vs {r['developer2']['name']}")
