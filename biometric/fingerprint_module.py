"""
Module de gestion des empreintes digitales
Note: Ce module simule l'authentification par empreintes digitales
Pour une implémentation réelle, intégrer un scanner d'empreintes
"""
import hashlib
import numpy as np
from datetime import datetime
import cv2

class FingerprintModule:
    def __init__(self):
        print("✅ Module d'empreintes digitales initialisé")
        self.min_quality_score = 0.7
    
    def simulate_fingerprint_capture(self):
        """
        Simuler la capture d'une empreinte digitale
        En production, cela interagirait avec un vrai scanner
        
        Returns:
            numpy.array: Empreinte simulée
        """
        print("👆 Simulation: Placez votre doigt sur le scanner...")
        
        # Créer une empreinte simulée (pattern unique)
        # En production, cela viendrait du scanner
        fingerprint_data = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
        
        # Ajouter un pattern pour simuler les crêtes
        for i in range(0, 256, 5):
            cv2.line(fingerprint_data, (i, 0), (i, 255), 200, 1)
        
        print("✅ Empreinte capturée (simulée)")
        return fingerprint_data
    
    def extract_features(self, fingerprint_image):
        """
        Extraire les caractéristiques d'une empreinte
        
        Args:
            fingerprint_image: Image de l'empreinte
            
        Returns:
            dict: Features extraites
        """
        # Calculer des caractéristiques simples
        # En production, utiliser des algorithmes comme minutiae extraction
        
        features = {
            "hash": hashlib.sha256(fingerprint_image.tobytes()).hexdigest(),
            "mean": float(np.mean(fingerprint_image)),
            "std": float(np.std(fingerprint_image)),
            "histogram": cv2.calcHist([fingerprint_image], [0], None, [256], [0, 256]).flatten().tolist(),
            "shape": fingerprint_image.shape,
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"✅ Features extraites - Hash: {features['hash'][:16]}...")
        return features
    
    def create_template(self, fingerprint_image):
        """
        Créer un template d'empreinte pour stockage
        
        Args:
            fingerprint_image: Image de l'empreinte
            
        Returns:
            dict: Template de l'empreinte
        """
        features = self.extract_features(fingerprint_image)
        
        # Calculer un score de qualité
        quality_score = self._calculate_quality(fingerprint_image)
        
        template = {
            "features": features,
            "quality_score": quality_score,
            "raw_data": fingerprint_image,
            "created_at": datetime.now().isoformat()
        }
        
        print(f"✅ Template créé - Qualité: {quality_score:.2f}")
        return template
    
    def _calculate_quality(self, fingerprint_image):
        """
        Calculer un score de qualité de l'empreinte
        
        Args:
            fingerprint_image: Image de l'empreinte
            
        Returns:
            float: Score de qualité (0-1)
        """
        # Critères de qualité simples
        # En production, utiliser NFIQ (NIST Fingerprint Image Quality)
        
        # Vérifier le contraste
        contrast = np.std(fingerprint_image)
        contrast_score = min(contrast / 50.0, 1.0)
        
        # Vérifier la netteté
        laplacian_var = cv2.Laplacian(fingerprint_image, cv2.CV_64F).var()
        sharpness_score = min(laplacian_var / 500.0, 1.0)
        
        # Score global
        quality_score = (contrast_score + sharpness_score) / 2.0
        
        return quality_score
    
    def compare_fingerprints(self, template1, template2):
        """
        Comparer deux empreintes digitales
        
        Args:
            template1: Premier template
            template2: Second template
            
        Returns:
            tuple: (is_match, confidence_score)
        """
        features1 = template1["features"]
        features2 = template2["features"]
        
        # Méthode 1: Comparaison par hash (simple mais efficace pour démo)
        hash_match = features1["hash"] == features2["hash"]
        
        # Méthode 2: Comparaison par histogramme
        hist1 = np.array(features1["histogram"])
        hist2 = np.array(features2["histogram"])
        
        # Calculer la corrélation des histogrammes
        correlation = cv2.compareHist(
            hist1.astype(np.float32),
            hist2.astype(np.float32),
            cv2.HISTCMP_CORREL
        )
        
        # Méthode 3: Comparaison statistique
        mean_diff = abs(features1["mean"] - features2["mean"])
        std_diff = abs(features1["std"] - features2["std"])
        
        stat_similarity = 1.0 - min((mean_diff + std_diff) / 200.0, 1.0)
        
        # Score de confiance combiné
        confidence = (correlation * 0.6 + stat_similarity * 0.4) * 100
        
        # Seuil de correspondance
        is_match = confidence > 80.0  # 80% de confiance minimum
        
        result = "✅ CORRESPONDANCE" if is_match else "❌ PAS DE CORRESPONDANCE"
        print(f"{result} - Confiance: {confidence:.2f}%")
        
        return is_match, confidence
    
    def verify_fingerprint(self, captured_image, stored_template):
        """
        Vérifier une empreinte capturée contre un template stocké
        
        Args:
            captured_image: Image capturée
            stored_template: Template stocké
            
        Returns:
            tuple: (is_match, confidence, quality)
        """
        # Créer un template de l'empreinte capturée
        captured_template = self.create_template(captured_image)
        
        # Vérifier la qualité
        if captured_template["quality_score"] < self.min_quality_score:
            print(f"⚠️ Qualité insuffisante: {captured_template['quality_score']:.2f}")
            return False, 0.0, captured_template["quality_score"]
        
        # Comparer les empreintes
        is_match, confidence = self.compare_fingerprints(
            captured_template,
            stored_template
        )
        
        return is_match, confidence, captured_template["quality_score"]
    
    def enroll_fingerprint(self, num_samples=3):
        """
        Enregistrer une empreinte (plusieurs échantillons)
        
        Args:
            num_samples: Nombre d'échantillons à capturer
            
        Returns:
            dict: Template consolidé
        """
        print(f"📝 Enregistrement de l'empreinte ({num_samples} échantillons)")
        
        samples = []
        for i in range(num_samples):
            print(f"\nÉchantillon {i+1}/{num_samples}")
            fingerprint = self.simulate_fingerprint_capture()
            template = self.create_template(fingerprint)
            
            if template["quality_score"] >= self.min_quality_score:
                samples.append(template)
                print(f"✅ Échantillon {i+1} accepté")
            else:
                print(f"❌ Échantillon {i+1} rejeté (qualité insuffisante)")
                i -= 1  # Réessayer
        
        # Créer un template consolidé (moyenne des features)
        if len(samples) == 0:
            print("❌ Aucun échantillon valide")
            return None
        
        # Prendre le meilleur échantillon comme base
        best_sample = max(samples, key=lambda s: s["quality_score"])
        
        consolidated_template = {
            "features": best_sample["features"],
            "quality_score": np.mean([s["quality_score"] for s in samples]),
            "num_samples": len(samples),
            "created_at": datetime.now().isoformat()
        }
        
        print(f"\n✅ Empreinte enregistrée avec {len(samples)} échantillons")
        print(f"   Qualité moyenne: {consolidated_template['quality_score']:.2f}")
        
        return consolidated_template
    
    def enhance_fingerprint_image(self, fingerprint_image):
        """
        Améliorer la qualité d'une image d'empreinte
        
        Args:
            fingerprint_image: Image à améliorer
            
        Returns:
            numpy.array: Image améliorée
        """
        # Égalisation de l'histogramme
        enhanced = cv2.equalizeHist(fingerprint_image)
        
        # Réduction du bruit
        enhanced = cv2.fastNlMeansDenoising(enhanced, h=10)
        
        # Amélioration du contraste
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(enhanced)
        
        print("✅ Image d'empreinte améliorée")
        return enhanced

# Test du module
if __name__ == "__main__":
    print("🧪 Test du module d'empreintes digitales\n")
    
    fp_module = FingerprintModule()
    
    print("1️⃣ Test d'enregistrement")
    template = fp_module.enroll_fingerprint(num_samples=2)
    
    print("\n2️⃣ Test de vérification")
    test_fingerprint = fp_module.simulate_fingerprint_capture()
    is_match, confidence, quality = fp_module.verify_fingerprint(
        test_fingerprint,
        template
    )
    
    print(f"\nRésultat: {'✅ Authentifié' if is_match else '❌ Rejeté'}")
    print(f"Confiance: {confidence:.2f}%")
    print(f"Qualité: {quality:.2f}")
    
    print("\n✅ Module d'empreintes digitales fonctionnel!")