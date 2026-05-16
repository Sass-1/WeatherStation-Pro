# WeatherStation Pro — Station météo automatisée

##  Membres du groupe

| Nom | Rôle |
|-----|------|
| **Dülze Hkloë Sassie Shaikelta LOUIS** | Développeur principal & Architecte logiciel |
| **Jean Jifferson DELLY** | Responsable matériel & Documentation|

##  Description du projet

**WeatherStation Pro** est une station météo industrielle simulée sur le Raspberry Pi Pico avec MicroPython. Elle mesure simultanément la température et l'humidité dans deux zones distinctes (via deux capteurs DHT22), la pression atmosphérique (BMP180) et la qualité de l'air (CO2 simulé par un potentiomètre).

Les données s'affichent sur un écran OLED organisé en quatre écrans navigables grâce à un bouton-poussoir. Une LED RGB indique l'état global du système (vert = normal, rouge = alerte température/CO2, bleu = alerte humidité). Un buzzer émet trois types de sons distincts selon le type d'alerte détecté, tandis qu'un servomoteur simule une ventilation automatique qui s'active dès que la température dépasse 35°C ou que le taux de CO2 dépasse 70%.

Un système d'historique min/max maintient en mémoire les valeurs extrêmes observées depuis le démarrage, et un second bouton permet de couper instantanément l'alarme sonore en cas de besoin.

##  Lien de simulation Wokwi

 [Cliquez ici pour ouvrir la simulation](https://wokwi.com/projects/463290964811699201)

##  Capture d'écran de la simulation

![Simulation](simulation.png)

##  Composants utilisés

| Composant | Quantité | Rôle |
|-----------|----------|------|
| Raspberry Pi Pico | 1 | Microcontrôleur principal (RP2040) |
| Capteur DHT22 | 2 | Mesure de température + humidité (2 zones) |
| Capteur BMP180 | 1 | Mesure de pression atmosphérique + température |
| Écran OLED SSD1306 (I2C) | 1 | Affichage du tableau de bord (4 écrans) |
| LED RGB (cathode commune) | 1 | Indicateur visuel d'état (vert/rouge/bleu) |
| Servomoteur SG90 | 1 | Simulation d'une ventilation automatique |
| Buzzer passif | 1 | Alertes sonores différenciées |
| Bouton-poussoir | 2 | Navigation entre écrans / Reset alarme |
| Potentiomètre 10 kΩ | 1 | Simulation du niveau de CO2 |
| Résistance 220 Ω | 3 | Protection des broches R/G/B de la LED RGB |
| Breadboard | 1 | Distribution de l'alimentation 3V3 et GND |
| Câbles Dupont | ~30 | Connexions |

##  Architecture logicielle

Le code est organisé en **8 sections claires** :
1. **Imports & Initialisation** — Configuration des broches et capteurs
2. **Variables globales** — État du système et valeurs des capteurs
3. **Fonctions utilitaires** — LED RGB et buzzer
4. **Lecture des capteurs** — Mise à jour synchronisée des valeurs
5. **Affichage OLED** — Gestion des 4 écrans
6. **Logique métier** — Alertes (machine à états) et gestion des boutons
7. **Écran de démarrage** — Splash screen
8. **Boucle principale** — Orchestration de toutes les fonctions

###  Concepts techniques implémentés

- **Communication I2C partagée** entre l'OLED (0x3C) et le BMP180 (0x77)
- **PWM** pour le contrôle de la LED RGB (synthèse additive des couleurs)
- **PWM 50 Hz** pour le servomoteur avec calibration optimisée pour Wokwi
- **Conversion ADC** 16 bits pour le potentiomètre
- **Anti-rebond logiciel** pour les boutons (détection de front descendant à 300 ms)
- **Machine à états finis** pour la gestion des alertes
- **Détection de changement d'état** pour le servo (évite les ordres redondants)
- **Séparation des slices PWM** entre servo (slice 0) et buzzer (slice 2) pour éviter les conflits hardware

##  Répartition du travail

| Étudiant | Tâches réalisées |
|----------|------------------|
| **Sassie LOUIS** | Conception de l'architecture, programmation des modules capteurs (DHT22, BMP180, ADC), implémentation de la logique d'alertes en machine à états, gestion PWM (LED RGB, servo, buzzer), intégration finale |
| **Jean Jifferson DELLY** | Câblage complet du diagramme Wokwi, rédaction des bibliothèques externes (`servo.py`, `bmp180.py`), tests et validation par scénarios, rédaction du README, préparation des supports de soutenance |

##  Tests réalisés

| Test | Résultat attendu | Résultat obtenu | OK/NOK |
|------|------------------|-----------------|--------|
| Démarrage du système | Affichage splash screen + LED verte | Identique | ✅ |
| Lecture des 2 DHT22 | Valeurs température/humidité affichées et indépendantes | Identique | ✅ |
| Lecture BMP180 | Pression et température affichées sur écran 2 | Identique | ✅ |
| Lecture potentiomètre | CO2 varie de 0% à 100% en tournant le potard | Identique | ✅ |
| Navigation 4 écrans | Le bouton vert cycle entre les écrans 1/4, 2/4, 3/4, 4/4 | Identique | ✅ |
| Alerte température > 35°C | LED rouge + 2 bips + servo à 90° | Identique | ✅ |
| Alerte humidité > 80% | LED bleue + 1 bip long grave | Identique | ✅ |
| Alerte CO2 > 70% | LED rouge + 3 bips aigus + servo à 90° | Identique | ✅ |
| Transition entre alertes | Le bon son est rejoué à chaque changement d'alerte | Identique | ✅ |
| Reset alarme | Le bouton rouge coupe immédiatement le buzzer | Identique | ✅ |
| Historique min/max | Les valeurs min/max sont mises à jour en temps réel | Identique | ✅ |
| Retour à la normale | LED verte + servo à 0° + silence | Identique | ✅ |

##  Améliorations possibles

- **Enregistrement des données** sur carte SD ou en mémoire flash pour analyse longue durée
- **Connexion WiFi** (via Pico W) pour envoyer les données sur une plateforme cloud
- **Interface mobile** pour visualiser les données à distance
- **Système de seuils ajustables** via les boutons (sans modifier le code)
- **Affichage graphique** des courbes de température sur l'OLED
- **Calibration automatique** du capteur CO2 simulé
- **Mode économie d'énergie** quand aucune alerte n'est active

##  Difficultés rencontrées

1. **Conflit PWM entre le servo et le buzzer** : initialement câblés sur GP16 et GP17, ces deux broches partagent le même *slice* PWM du RP2040 (slice 0). Le changement de fréquence du buzzer perturbait le signal 50 Hz du servo, l'empêchant de bouger. Résolu en déplaçant le buzzer sur GP20 (slice 2 indépendant).

2. **Calibration du servomoteur sur Wokwi** : les valeurs PWM par défaut pour un SG90 ne correspondaient pas exactement au comportement du simulateur. Ajustement empirique des duty cycles min/max (1802 et 7864 sur une échelle 16 bits).

3. **Gestion des transitions entre types d'alertes** : avec un simple booléen `alarme_active`, le passage d'une alerte humidité à une alerte température ne déclenchait pas le bon son. Refactorisé en machine à états finis avec mémorisation du type d'alerte courant.

4. **Compatibilité BMP280 → BMP180** : le PDF demandait un BMP280, mais seul le BMP180 est disponible sur Wokwi. Adaptation de la bibliothèque pour gérer le protocole I2C du BMP180 (adresse 0x77 et registres de calibration différents).

##  Informations du projet

- **Cours** : Électronique, Prototypage & Robotique
- **Institution** : EIC 2026
- **Mentor** : Carlos Yfrazin (carlos.yfrasin@uniq.edu)
- **Date de rendu** : 16 mai 2026
- **Soutenance** : Mai 2026