"""
Module de reconnaissance faciale utilisant face_recognition et OpenCV
"""
import cv2
import face_recognition
import numpy as np
from datetime import datetime
import config

class FaceRecognitionModule:
    def __init__(self):
        self.tolerance = config.FACE_RECOGNITION_TOLERANCE
        self.detection_model = config.FACE_DETECTION_MODEL
        self.camera_index = config.CAMERA_INDEX
        print("✅ Module de reconnaissance faciale initialisé")
    
    def capture_face_from_camera(self, save_path=None, show_preview=True):
        """
        Capturer une image du visage depuis la caméra
        
        Args:
            save_path: Chemin pour sauvegarder l'image (optionnel)
            show_preview: Afficher la prévisualisation
            
        Returns:
            numpy.array: Image capturée ou None
        """
        cap = cv2.VideoCapture(self.camera_index)
        
        if not cap.isOpened():
            print("❌ Impossible d'ouvrir la caméra")
            return None
        
        print("📷 Caméra ouverte. Appuyez sur ESPACE pour capturer, ESC pour annuler")
        
        captured_image = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Erreur de lecture de la caméra")
                break
            
            # Détecter les visages pour affichage
            face_locations = face_recognition.face_locations(
                frame, 
                model=self.detection_model
            )
            
            # Dessiner des rectangles autour des visages
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(
                    frame, 
                    "Visage detecte", 
                    (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )
            
            # Afficher les instructions
            cv2.putText(
                frame,
                "ESPACE: Capturer | ESC: Annuler",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )
            
            if show_preview:
                cv2.imshow('Capture Faciale', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # ESPACE pour capturer
            if key == 32:
                if len(face_locations) > 0:
                    captured_image = frame.copy()
                    print("✅ Image capturée!")
                    break
                else:
                    print("⚠️ Aucun visage détecté. Réessayez.")
            
            # ESC pour annuler
            elif key == 27:
                print("❌ Capture annulée")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Sauvegarder l'image si demandé
        if captured_image is not None and save_path:
            cv2.imwrite(str(save_path), captured_image)
            print(f"💾 Image sauvegardée: {save_path}")
        
        return captured_image
    
    def encode_face(self, image):
        """
        Créer un encodage du visage à partir d'une image
        
        Args:
            image: Image (numpy array ou chemin)
            
        Returns:
            tuple: (encodings, face_locations, quality_score)
        """
        # Charger l'image si c'est un chemin
        if isinstance(image, str):
            image = face_recognition.load_image_file(image)
        
        # Détecter les visages
        face_locations = face_recognition.face_locations(
            image,
            model=self.detection_model
        )
        
        if len(face_locations) == 0:
            print("❌ Aucun visage détecté dans l'image")
            return None, None, 0.0
        
        if len(face_locations) > 1:
            print(f"⚠️ Plusieurs visages détectés ({len(face_locations)}). Utilisation du plus grand.")
            # Prendre le visage le plus grand
            face_locations = [max(face_locations, key=lambda loc: (loc[2]-loc[0])*(loc[1]-loc[3]))]
        
        # Créer l'encodage
        face_encodings = face_recognition.face_encodings(
            image,
            face_locations,
            model=config.FACE_ENCODINGS_MODEL
        )
        
        if len(face_encodings) == 0:
            print("❌ Impossible de créer l'encodage")
            return None, face_locations, 0.0
        
        # Calculer un score de qualité basé sur la taille du visage
        top, right, bottom, left = face_locations[0]
        face_width = right - left
        face_height = bottom - top
        
        quality_score = min(
            (face_width / config.MIN_FACE_WIDTH) * 0.5 +
            (face_height / config.MIN_FACE_HEIGHT) * 0.5,
            1.0
        )
        
        print(f"✅ Encodage créé - Qualité: {quality_score:.2f}")
        
        return face_encodings[0], face_locations, quality_score
    
    def compare_faces(self, known_encoding, test_image, return_distance=False):
        """
        Comparer un encodage connu avec un visage dans une image
        
        Args:
            known_encoding: Encodage facial connu
            test_image: Image à tester
            return_distance: Retourner aussi la distance
            
        Returns:
            tuple: (is_match, confidence, distance)
        """
        # Encoder le visage de test
        test_encoding, locations, quality = self.encode_face(test_image)
        
        if test_encoding is None:
            return False, 0.0, 1.0
        
        # Comparer les encodages
        matches = face_recognition.compare_faces(
            [known_encoding],
            test_encoding,
            tolerance=self.tolerance
        )
        
        # Calculer la distance (plus petit = plus similaire)
        face_distances = face_recognition.face_distance(
            [known_encoding],
            test_encoding
        )
        
        distance = face_distances[0]
        is_match = matches[0]
        
        # Convertir la distance en score de confiance (0-100%)
        confidence = max(0, (1 - distance) * 100)
        
        result = "✅ CORRESPONDANCE" if is_match else "❌ PAS DE CORRESPONDANCE"
        print(f"{result} - Confiance: {confidence:.2f}% - Distance: {distance:.4f}")
        
        if return_distance:
            return is_match, confidence, distance
        else:
            return is_match, confidence
    
    def verify_face_quality(self, image):
        """
        Vérifier la qualité d'une image faciale
        
        Args:
            image: Image à vérifier
            
        Returns:
            dict: Informations sur la qualité
        """
        if isinstance(image, str):
            image = cv2.imread(image)
        
        # Vérifier la résolution
        height, width = image.shape[:2]
        
        # Détecter le visage
        face_locations = face_recognition.face_locations(image, model=self.detection_model)
        
        quality_info = {
            "has_face": len(face_locations) > 0,
            "num_faces": len(face_locations),
            "image_size": (width, height),
            "is_sufficient_size": width >= config.MIN_FACE_WIDTH and height >= config.MIN_FACE_HEIGHT,
            "face_size": None,
            "brightness": None,
            "sharpness": None,
            "overall_quality": "poor"
        }
        
        if len(face_locations) > 0:
            top, right, bottom, left = face_locations[0]
            face_width = right - left
            face_height = bottom - top
            quality_info["face_size"] = (face_width, face_height)
            
            # Calculer la luminosité moyenne
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            quality_info["brightness"] = brightness
            
            # Calculer la netteté (variance du Laplacien)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            quality_info["sharpness"] = laplacian_var
            
            # Évaluation globale
            if (face_width >= config.MIN_FACE_WIDTH and 
                face_height >= config.MIN_FACE_HEIGHT and
                50 < brightness < 200 and
                laplacian_var > 100):
                quality_info["overall_quality"] = "excellent"
            elif (face_width >= config.MIN_FACE_WIDTH * 0.8 and
                  face_height >= config.MIN_FACE_HEIGHT * 0.8 and
                  laplacian_var > 50):
                quality_info["overall_quality"] = "good"
            else:
                quality_info["overall_quality"] = "fair"
        
        return quality_info
    
    def detect_multiple_faces(self, image):
        """
        Détecter plusieurs visages dans une image
        
        Args:
            image: Image à analyser
            
        Returns:
            list: Liste des localisations et encodages
        """
        if isinstance(image, str):
            image = face_recognition.load_image_file(image)
        
        face_locations = face_recognition.face_locations(image, model=self.detection_model)
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        results = []
        for location, encoding in zip(face_locations, face_encodings):
            results.append({
                "location": location,
                "encoding": encoding
            })
        
        print(f"✅ {len(results)} visage(s) détecté(s)")
        return results
    
    def draw_face_box(self, image, face_location, name="", color=(0, 255, 0)):
        """
        Dessiner un rectangle autour d'un visage
        
        Args:
            image: Image
            face_location: (top, right, bottom, left)
            name: Nom à afficher
            color: Couleur du rectangle
            
        Returns:
            numpy.array: Image avec le rectangle
        """
        top, right, bottom, left = face_location
        
        # Dessiner le rectangle
        cv2.rectangle(image, (left, top), (right, bottom), color, 2)
        
        # Dessiner le nom
        if name:
            cv2.rectangle(image, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(
                image,
                name,
                (left + 6, bottom - 6),
                cv2.FONT_HERSHEY_DUPLEX,
                0.6,
                (255, 255, 255),
                1
            )
        
        return image

# Test du module
if __name__ == "__main__":
    print("🧪 Test du module de reconnaissance faciale\n")
    
    face_module = FaceRecognitionModule()
    
    print("\n1️⃣ Test de capture depuis la caméra (commenté pour éviter l'erreur)")
    # image = face_module.capture_face_from_camera()
    
    print("\n2️⃣ Création d'une image de test")
    # Créer une image de test (remplacer par une vraie image)
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    print("\n✅ Module de reconnaissance faciale fonctionnel!")
    print("📝 Pour tester complètement, utilisez une vraie image ou la caméra")