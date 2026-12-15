import os
import sys
import mimetypes
import threading
import smtplib
from email.message import EmailMessage
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.utils import platform
from kivymd.app import MDApp
from kivymd.uix.filemanager import MDFileManager

GMAIL = "lamaralhadjmohand1@gmail.com"          # ton adresse Gmail
MOT_DE_PASSE_APP = "iyuy ybmz uftt tutm"    # mot de passe d'application ("    # mot de passe d'application (16 lettres)

KV = """
MDBoxLayout:
    orientation: "vertical"
    padding: "20dp"
    spacing: "14dp"
    #adaptive_height: True
 #   spacing: "10dp"
    MDIcon:
        icon: "email"
        pos_hint: {"centre_x": .5, "center_y": .5}

    MDLabel:
        text: "Envoi d'e-mail (Gmail)"
        font_style: "H5"
        theme_text_color: "Custom"
        text_color: "green"
        size_hint_y: None
        height: self.texture_size[1]

    MDTextField:
        id: dest
        hint_text: "Destinataire"
        mode: "rectangle"

    MDTextField:
        id: sujet
        hint_text: "Sujet"
        mode: "rectangle"

    MDTextField:
        id: message
        hint_text: "Message"
        mode: "rectangle"
        multiline: True
        max_height: "200dp"
    MDTextField:
        id: fichier
        hint_text: "Fichier joint (facultatif)"
        mode: "rectangle"
    #MDTextField:
       # id: fichier
        #hint_text: "Aucun fichier joint"
        #mode: "rectangle"
      #  multiline: True
        #max_height: "200dp"
    #MDLabel:
       # id: fichier_label
      #  text: "Aucun fichier joint"
     #   halign: "center"
    #    size_hint_y: None
       # pos_hint_x: 25
       # height: self.texture_size[1]
   
    #MDFillRoundFlatIconButton:
    MDRectangleFlatIconButton:
        icon: "paperclip"
        icon_color:"white"
        text: "Joindre un fichier"
        text_color:"white"
        md_bg_color:"blue"
        size_hint:(0.98, 0.07)
        pos_hint: {"center_x": .5}
        on_release: app.ouvrir_fichiers()

   # MDFillRoundFlatIconButton:
    MDRectangleFlatIconButton:
        id: btn
        icon: "send"
        icon_color:"white"
        text: "Envoyer"
        text_color:"white"
        md_bg_color:"green"
        size_hint:(0.98, 0.07)
        pos_hint: {"center_x": .5}
        on_release: app.envoyer()
    MDRectangleFlatIconButton:
        id: btnn
        icon: "send"
        icon_color:"white"
        text: "Quitter"
        text_color:"white"
        md_bg_color:"green"
        size_hint:(0.98, 0.07)
        pos_hint: {"center_x": .5}
        on_release: app.quitter()
        

    MDLabel:
        id: statut
        text: ""
        halign: "center"
"""

class GmailApp(MDApp):
    fichier = None

    def build(self):
        self.gestionnaire = MDFileManager(
            exit_manager=self.fermer_fichiers,
            select_path=self.apres_choix,
        )
        return Builder.load_string(KV)
    def on_start(self):
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([
                    Permission.READ_EXTERNAL_STORAGE,
                    Permission.WRITE_EXTERNAL_STORAGE,
                ])
            except Exception:
                pass  
    def ouvrir_fichiers(self):
        if platform == "android":
            from androidstorage4kivy import Chooser
            self.chooser = Chooser(self.apres_choix)
            self.chooser.choose_content("*/*")
        else:
            self.gestionnaire.show(os.path.expanduser("~"))

    def apres_choix(self, liste_uri):
        if not liste_uri:
            return
        try:
            from androidstorage4kivy import SharedStorage
            chemin = SharedStorage().copy_from_shared(liste_uri[0])
        except Exception as e:
            Clock.schedule_once(lambda dt: self._fin(f"Erreur fichier : {e}"))
            return
        Clock.schedule_once(lambda dt: self.mettre_chemin(chemin))

    def mettre_chemin(self, chemin):
        self.root.ids.fichier.text = chemin or ""
    
    def fermer_fichiers(self, *args):
        self.gestionnaire.close()

    
    def envoyer(self):
        ids = self.root.ids
        dest = ids.dest.text.strip()
        sujet = ids.sujet.text.strip()
        message = ids.message.text.strip()
        fichier = ids.fichier.text.strip()

        if not dest or not sujet or not message:
            ids.statut.text = "Remplis tous les champs."
            return

        ids.btn.disabled = True
        ids.statut.text = "Envoi en cours..."
        threading.Thread(
            target=self._envoyer_thread,
            args=(dest, sujet, message, fichier),
            daemon=True,
        ).start()
  
    def _envoyer_thread(self, dest, sujet, message, fichier):
        try:
            msg = EmailMessage()
            msg["From"] = GMAIL
            msg["To"] = dest
            msg["Subject"] = sujet
            msg.set_content(message)
            if fichier:
                if not os.path.isfile(fichier):
                    raise FileNotFoundError(f"Fichier introuvable : {fichier}")
                mime, _ = mimetypes.guess_type(fichier)
                maintype, subtype = (mime or "application/octet-stream").split("/", 1)
                with open(fichier, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype=maintype,
                        subtype=subtype,
                        filename=os.path.basename(fichier),
                    )

           
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as serveur:
                serveur.login(GMAIL, MOT_DE_PASSE_APP)
                serveur.send_message(msg)
            texte = "E-mail envoyé ✔"
        except smtplib.SMTPAuthenticationError:
            texte = "Erreur : adresse Gmail ou mot de passe d'application incorrect."
        except Exception as e:
            texte = f"Erreur : {e}"
        Clock.schedule_once(lambda dt: self._fin(texte))

    def _fin(self, texte):
        self.root.ids.statut.text = texte
        self.root.ids.btn.disabled = False
    def quitter(self):
        sys.exit()

GmailApp().run()
