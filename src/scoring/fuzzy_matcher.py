"""
Fuzzy matching algorithms for string similarity and validation.
"""

import re
from typing import List, Tuple, Dict, Any, Optional
from difflib import SequenceMatcher
import Levenshtein

from ..utils.logger import get_logger


class FuzzyMatcher:
    """
    Fuzzy matching algorithms for string similarity.
    
    Implements multiple algorithms:
    - Levenshtein distance
    - Jaro-Winkler similarity
    - Jaccard similarity
    - Cosine similarity
    - Soundex matching
    """
    
    def __init__(self):
        self.logger = get_logger("fuzzy_matcher")
        
        # Common medical abbreviations
        self.medical_abbreviations = {
            "MD": "Medical Doctor",
            "DO": "Doctor of Osteopathic Medicine",
            "NP": "Nurse Practitioner",
            "PA": "Physician Assistant",
            "RN": "Registered Nurse",
            "LPN": "Licensed Practical Nurse",
            "DDS": "Doctor of Dental Surgery",
            "DMD": "Doctor of Dental Medicine",
            "PharmD": "Doctor of Pharmacy",
            "PhD": "Doctor of Philosophy"
        }
        
        # Specialty mappings
        self.specialty_mappings = {
            "family medicine": ["family practice", "general practice", "primary care"],
            "internal medicine": ["internal med", "internist"],
            "cardiology": ["cardiac", "heart"],
            "dermatology": ["skin", "derm"],
            "orthopedics": ["ortho", "bone", "joint"],
            "pediatrics": ["pediatric", "children", "kids"],
            "psychiatry": ["mental health", "psychiatric"],
            "radiology": ["imaging", "x-ray", "mri", "ct"]
        }
    
    def calculate_similarity(self, str1: str, str2: str, 
                           algorithm: str = "levenshtein") -> float:
        """
        Calculate similarity between two strings.
        
        Args:
            str1: First string
            str2: Second string
            algorithm: Algorithm to use
            
        Returns:
            Similarity score (0-1)
        """
        if not str1 or not str2:
            return 0.0
        
        # Normalize strings
        str1_norm = self._normalize_string(str1)
        str2_norm = self._normalize_string(str2)
        
        if str1_norm == str2_norm:
            return 1.0
        
        if algorithm == "levenshtein":
            return self._levenshtein_similarity(str1_norm, str2_norm)
        elif algorithm == "jaro_winkler":
            return self._jaro_winkler_similarity(str1_norm, str2_norm)
        elif algorithm == "jaccard":
            return self._jaccard_similarity(str1_norm, str2_norm)
        elif algorithm == "cosine":
            return self._cosine_similarity(str1_norm, str2_norm)
        elif algorithm == "soundex":
            return self._soundex_similarity(str1_norm, str2_norm)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
    
    def find_best_match(self, target: str, candidates: List[str], 
                       threshold: float = 0.8) -> Optional[Tuple[str, float]]:
        """
        Find the best match for a target string from a list of candidates.
        
        Args:
            target: String to match
            candidates: List of candidate strings
            threshold: Minimum similarity threshold
            
        Returns:
            Tuple of (best_match, similarity_score) or None
        """
        if not target or not candidates:
            return None
        
        best_match = None
        best_score = 0.0
        
        for candidate in candidates:
            score = self.calculate_similarity(target, candidate)
            if score > best_score and score >= threshold:
                best_score = score
                best_match = candidate
        
        return (best_match, best_score) if best_match else None
    
    def match_medical_terms(self, term1: str, term2: str) -> float:
        """
        Match medical terms with special handling.
        
        Args:
            term1: First medical term
            term2: Second medical term
            
        Returns:
            Similarity score (0-1)
        """
        # Normalize medical terms
        norm1 = self._normalize_medical_term(term1)
        norm2 = self._normalize_medical_term(term2)
        
        # Check for exact match after normalization
        if norm1 == norm2:
            return 1.0
        
        # Check for abbreviation matches
        if self._check_abbreviation_match(norm1, norm2):
            return 0.9
        
        # Check for specialty mappings
        if self._check_specialty_match(norm1, norm2):
            return 0.8
        
        # Use standard similarity
        return self.calculate_similarity(norm1, norm2)
    
    def match_names(self, name1: str, name2: str) -> float:
        """
        Match names with special handling for medical names.
        
        Args:
            name1: First name
            name2: Second name
            
        Returns:
            Similarity score (0-1)
        """
        # Normalize names
        norm1 = self._normalize_name(name1)
        norm2 = self._normalize_name(name2)
        
        # Check for exact match
        if norm1 == norm2:
            return 1.0
        
        # Split names into parts
        parts1 = norm1.split()
        parts2 = norm2.split()
        
        # Check for partial matches
        if len(parts1) == 1 and len(parts2) == 1:
            # Single name comparison
            return self.calculate_similarity(parts1[0], parts2[0])
        
        # Multi-part name comparison
        return self._compare_name_parts(parts1, parts2)
    
    def _normalize_string(self, s: str) -> str:
        """
        Normalize string for comparison.
        
        Args:
            s: String to normalize
            
        Returns:
            Normalized string
        """
        if not s:
            return ""
        
        # Convert to lowercase
        s = s.lower()
        
        # Remove extra whitespace
        s = re.sub(r'\s+', ' ', s.strip())
        
        # Remove common punctuation
        s = re.sub(r'[^\w\s]', '', s)
        
        return s
    
    def _normalize_medical_term(self, term: str) -> str:
        """
        Normalize medical term.
        
        Args:
            term: Medical term to normalize
            
        Returns:
            Normalized medical term
        """
        if not term:
            return ""
        
        # Convert to lowercase
        term = term.lower()
        
        # Remove extra whitespace
        term = re.sub(r'\s+', ' ', term.strip())
        
        # Remove common medical punctuation
        term = re.sub(r'[^\w\s]', '', term)
        
        # Handle common medical abbreviations
        for abbrev, full in self.medical_abbreviations.items():
            if abbrev.lower() in term:
                term = term.replace(abbrev.lower(), full.lower())
        
        return term
    
    def _normalize_name(self, name: str) -> str:
        """
        Normalize name for comparison.
        
        Args:
            name: Name to normalize
            
        Returns:
            Normalized name
        """
        if not name:
            return ""
        
        # Convert to lowercase
        name = name.lower()
        
        # Remove extra whitespace
        name = re.sub(r'\s+', ' ', name.strip())
        
        # Remove common name prefixes/suffixes
        name = re.sub(r'\b(dr|doctor|prof|professor)\b', '', name)
        
        # Remove common name suffixes
        name = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', name)
        
        # Remove extra whitespace again
        name = re.sub(r'\s+', ' ', name.strip())
        
        return name
    
    def _levenshtein_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate Levenshtein similarity.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        distance = Levenshtein.distance(str1, str2)
        max_length = max(len(str1), len(str2))
        
        if max_length == 0:
            return 1.0
        
        return 1.0 - (distance / max_length)
    
    def _jaro_winkler_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate Jaro-Winkler similarity.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        return Levenshtein.jaro_winkler(str1, str2)
    
    def _jaccard_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate Jaccard similarity.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        set1 = set(str1.split())
        set2 = set(str2.split())
        
        if not set1 and not set2:
            return 1.0
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def _cosine_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate cosine similarity.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        # Simple word-based cosine similarity
        words1 = set(str1.split())
        words2 = set(str2.split())
        
        if not words1 and not words2:
            return 1.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def _soundex_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate Soundex similarity.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        soundex1 = self._soundex(str1)
        soundex2 = self._soundex(str2)
        
        return 1.0 if soundex1 == soundex2 else 0.0
    
    def _soundex(self, word: str) -> str:
        """
        Calculate Soundex code for a word.
        
        Args:
            word: Word to encode
            
        Returns:
            Soundex code
        """
        if not word:
            return ""
        
        word = word.upper()
        
        # Keep first letter
        soundex = word[0]
        
        # Replace consonants with digits
        replacements = {
            'B': '1', 'F': '1', 'P': '1', 'V': '1',
            'C': '2', 'G': '2', 'J': '2', 'K': '2', 'Q': '2', 'S': '2', 'X': '2', 'Z': '2',
            'D': '3', 'T': '3',
            'L': '4',
            'M': '5', 'N': '5',
            'R': '6'
        }
        
        for char in word[1:]:
            if char in replacements:
                soundex += replacements[char]
        
        # Remove duplicates
        result = soundex[0]
        for char in soundex[1:]:
            if char != result[-1]:
                result += char
        
        # Pad with zeros
        result = result.ljust(4, '0')
        
        return result[:4]
    
    def _check_abbreviation_match(self, term1: str, term2: str) -> bool:
        """
        Check if terms match through abbreviations.
        
        Args:
            term1: First term
            term2: Second term
            
        Returns:
            True if abbreviation match found
        """
        for abbrev, full in self.medical_abbreviations.items():
            if (abbrev.lower() in term1 and full.lower() in term2) or \
               (abbrev.lower() in term2 and full.lower() in term1):
                return True
        return False
    
    def _check_specialty_match(self, term1: str, term2: str) -> bool:
        """
        Check if terms match through specialty mappings.
        
        Args:
            term1: First term
            term2: Second term
            
        Returns:
            True if specialty match found
        """
        for specialty, variations in self.specialty_mappings.items():
            if specialty in term1 and any(var in term2 for var in variations):
                return True
            if specialty in term2 and any(var in term1 for var in variations):
                return True
        return False
    
    def _compare_name_parts(self, parts1: List[str], parts2: List[str]) -> float:
        """
        Compare name parts.
        
        Args:
            parts1: First name parts
            parts2: Second name parts
            
        Returns:
            Similarity score (0-1)
        """
        if not parts1 or not parts2:
            return 0.0
        
        # Check for exact match
        if parts1 == parts2:
            return 1.0
        
        # Check for partial matches
        matches = 0
        total_parts = max(len(parts1), len(parts2))
        
        for part1 in parts1:
            for part2 in parts2:
                if self.calculate_similarity(part1, part2) > 0.8:
                    matches += 1
                    break
        
        return matches / total_parts if total_parts > 0 else 0.0
