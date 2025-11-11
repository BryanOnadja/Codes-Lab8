import time
import math

# ----- Configuration générale -----
SERVO_NAMES = ["epaule", "coude"]
ANGLES = list(range(0, 181, 10))
CALIBRATION_FILE = "calibration_donnees_X.txt"  # Remplace X par ton ID unique

# Conversion angle -> PWM (ajuste si besoin)
def traduit(angle: float) -> int:
    duty_min = 1638  # 500 µs
    duty_max = 8192  # 2500 µs
    angle = max(0, min(180, angle))
    return int(duty_min + (angle / 180.0) * (duty_max - duty_min))

# Simulation d'envoi d'un angle à un servo
def envoyer_angle(servo_name, angle):
    pwm = traduit(angle)
    print(f"Servo: {servo_name}, Angle envoyé: {angle} (PWM: {pwm})")
    # Ici, tu ajouteras la vraie commande matériel si besoin
    time.sleep(1)

# --- Calibration : boucle d'envoi et prise de mesures ---
def calibration_procedure():
    for servo_name in SERVO_NAMES:
        print(f"\nCalibration du servo {servo_name} :")
        for angle in ANGLES:
            envoyer_angle(servo_name, angle)
            print(f"Mesure l'angle réel avec un rapporteur (servo: {servo_name}, demandé: {angle}°)")
            print(f"Note la mesure dans calibration_donnees_X.txt : '{angle} angle_reel'\n")
        print("Fin de la série de mesures pour ce servo.")

# --- Lecture du fichier et calcul de table d'erreurs ---
def calibration_configuration(fichier):
    tables_erreurs = {"epaule": {}, "coude": {}}
    current_servo = None
    with open(fichier) as f:
        for ligne in f:
            l = ligne.strip()
            if l.startswith("# Servo:"):
                if "epaule" in l:
                    current_servo = "epaule"
                elif "coude" in l:
                    current_servo = "coude"
            elif l and current_servo:
                parts = l.split()
                if len(parts) == 2:
                    angle_voulu, angle_reel = map(float, parts)
                    tables_erreurs[current_servo][int(angle_voulu)] = angle_reel - angle_voulu
    return tables_erreurs

# --- Interpolation linéaire de l'erreur ---
def erreur_interpolee(angle, table_erreur):
    points = sorted(table_erreur.keys())
    if angle <= points[0]:
        return table_erreur[points[0]]
    if angle >= points[-1]:
        return table_erreur[points[-1]]
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        if a <= angle <= b:
            ea, eb = table_erreur[a], table_erreur[b]
            # interpolation
            return ea + (eb - ea) * ((angle - a) / (b - a))
    return 0.0

# --- Envoi compensé ---
def envoyer_angles_compenses(angle_epaule, angle_coude, table_erreurs):
    erreur_epaule = erreur_interpolee(angle_epaule, table_erreurs["epaule"])
    erreur_coude = erreur_interpolee(angle_coude, table_erreurs["coude"])
    angle_corrige_epaule = angle_epaule + erreur_epaule
    angle_corrige_coude = angle_coude + erreur_coude
    envoyer_angle("epaule", angle_corrige_epaule)
    envoyer_angle("coude", angle_corrige_coude)
    return angle_corrige_epaule, angle_corrige_coude

if __name__ == "__main__":
    calibration_procedure()
    # Après saisie manuelle dans calibration_donnees_X.txt,
    # Effectue la lecture et compensation :
    # tables_erreurs = calibration_configuration(CALIBRATION_FILE)
    # angle_epaule, angle_coude = 45, 70  # exemple
    # envoyer_angles_compenses(angle_epaule, angle_coude, tables_erreurs)


