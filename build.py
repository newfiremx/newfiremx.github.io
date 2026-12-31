# Genera todas las páginas del sitio en español (raíz) e inglés (/en/).
# Uso: python3 build.py
#
# Para agregar un video: ponlo en la lista "videos" del recurso al que pertenece (ES o EN),
# o en EXTRA_VIDEOS si no pertenece a ningún recurso. Luego ejecuta python3 build.py.
import os, shutil, html, json, datetime
from PIL import Image

import hashlib
# Versión de los archivos de estilo y script: cambia sola cuando cambian, para que el navegador no use una copia vieja.
CSS_V = hashlib.md5(open("assets/style.css", "rb").read()).hexdigest()[:8]
JS_V = hashlib.md5(open("assets/site.js", "rb").read()).hexdigest()[:8]

METRICOOL_HASH = "5c734eda42f7648c225735ff21d05cae"  # contador de visitas de Metricool (marca Newfire)
# Formularios de Brevo que entregan el capítulo 1 por correo (uno por idioma, cada uno con su lista y su correo de bienvenida).
BREVO_FORM = dict(
    es="https://878a042f.sibforms.com/serve/MUIFAJk5Wk-B6qu55RMb0Qabm6mM6QsrKF3jU_bpNk6eZws20RElXKdEWz71EnTRNUEn9S3hBTjfRw9kDiiTbdR9Tt1fXekXLH5OMJyFnT4evdGm7_bZOyUhxVvSsxgLbHbP_4Rh5YnAiNFZJ4YTbE05eIQWRFk2isdcUzihfXwNaGBAqijmz1okmqBp30CigtaYOOTGurqvpK1Hqw==",
    en="https://878a042f.sibforms.com/serve/MUIFABfAtqJRgBnwUgB-8M8O364Nrr3seS_aicFzE06IR-wChavAihwImmGZ_evOTPFvN8z06n3x2Oa0LCzkveJnxwfHb8N412p8ZHNnvX9sevhyFo_VMDwTKk6os2ltm2PGbZQs2z_QgCgeZsOJGMK-ldvq6KRkTus06fl_0FkBIw6R7qk7POK4oSbRvXfSDMiy3f2a6fYnKwE8ag==",
)

# Formulario de Brevo para los mensajes de Contacto (uno por idioma). Vacío = el botón abre la app de correo.
# Cada mensaje llega a info@newfire.mx por una automatización de Brevo que avisa al enviarse el formulario.
_BC = "https://878a042f.sibforms.com/serve/MUIFAKRwMIt9W56hGVWPHgE6vlUjvSccqDON_dssfWsJx0PQTPgIy9IPFoquPpUr1SSVi-JKm1PHVqPDgKSULj3lU5qHY5c5fE78v98mylwkObsyggQteEG4Ndtfkio0kmtWOQZ6Bl1JRZjn5FgKGrnEkoFWEsSQL81mPBvXmRblC6y5sMuj_nhU6YW_fDaDLw8XcDpjWoSzn3-0ng=="  # formulario «Contacto - pagina newfire.mx», lista #5
BREVO_CONTACT = dict(es=_BC, en=_BC)

T = {
 "es": dict(
  base="", nav=[("", "Inicio"), ("recursos/", "Recursos"), ("novelas/", "Novelas"), ("videos/", "Videos"), ("podcast/", "Podcast"), ("nosotros/", "Nosotros"), ("contacto/", "Contacto")],
  footer_tag="Encendiendo corazones para Cristo en Estados Unidos, México y Sudamérica.",
  nav_h="Páginas", contact_h="Contacto", country="México", rights="© 2026 NewFire. Todos los derechos reservados.",
  other="English", other_label="Ver esta página en inglés", skip="Saltar al contenido",
 ),
 "en": dict(
  base="en/", nav=[("", "Home"), ("resources/", "Resources"), ("novels/", "Novels"), ("videos/", "Videos"), ("podcast/", "Podcast"), ("about/", "About"), ("contact/", "Contact")],
  footer_tag="Igniting hearts for Christ across the United States, Mexico, and South America.",
  nav_h="Pages", contact_h="Contact", country="Mexico", rights="© 2026 NewFire. All rights reserved.",
  other="Español", other_label="View this page in Spanish", skip="Skip to content",
 ),
}

# ---------------- Recursos ----------------
# Cada recurso tiene su propia página. "videos" lleva (id de YouTube, título) por idioma.
# "ask": True = se pide por correo (estudio escrito). Sin videos y sin ask = "Próximamente".
RES = [
 dict(slug=("como-leer-la-biblia", "how-to-read-the-bible"), cat="study",
      t=("Una forma de cómo leer la Biblia", "One Way to Read the Bible"),
      d=("Estudio bíblico 1 de NEWFIRE: tres preguntas sencillas para leer cualquier pasaje, practicando con Mateo 11:28-30.",
         "NEWFIRE Bible Study 1: three simple questions to read any passage, practicing with Matthew 11:28-30."),
      files=dict(es="estudio-biblico-1-como-leer-la-biblia", en="bible-study-1-how-to-read-the-bible"),
      study_video=dict(es=("Vx83EuFEIi8", "El código secreto de Miqueas: mundo espiritual (Dios vence en el caos)"),
                       en=("s3L2nXmnOdQ", "The Secret Code of Micah: Spiritual World (How God's Radical Mercy Conquers Chaos)")),
      videos=dict(es=[], en=[])),
 dict(slug=('como-arbol-junto-al-agua', 'like-a-tree-by-the-water'), cat='study',
      t=('Como árbol junto al agua: meditar en la Palabra', 'Like a Tree by the Water: Meditating on God’s Word'),
      d=('Estudio bíblico 2 de NEWFIRE: el que se goza en la Palabra de Dios y medita en ella de día y de noche es como un árbol que no se seca (Salmo 1).',
         'NEWFIRE Bible Study 2: the one who delights in God’s Word and meditates on it day and night is like a tree that does not wither (Psalm 1).'),
      files=dict(es='estudio-biblico-2-como-arbol-junto-al-agua', en='bible-study-2-like-a-tree-by-the-water'),
      study_video=dict(es=('byiXvPs6u4w', 'La Biblia a través del tiempo'),
                       en=('Dj1SEWQjtIw', 'I Shall Not Fear · Psalm 23')),
      videos=dict(es=[], en=[])),
 dict(slug=("aprendamos-a-orar", "learning-to-pray"), cat="prayer",
      t=("Aprendamos a orar con el Padre Nuestro", "Learning to Pray with the Lord’s Prayer"),
      d=("Oración 1 de NEWFIRE: la oración que Jesús enseñó, frase por frase, para orar con tus propias palabras (Mateo 6:9-13).",
         "NEWFIRE Prayer 1: the prayer Jesus taught, phrase by phrase, so you can pray in your own words (Matthew 6:9-13)."),
      files=dict(es="oracion-1-aprendamos-a-orar", en="prayer-1-learning-to-pray"),
      study_video=dict(es=("8zQ2RMmV-6I", "Probar vs. tentar: la diferencia que cambia tu forma de ver el sufrimiento"),
                       en=("Dj1SEWQjtIw", "I Shall Not Fear · Psalm 23")),
      videos=dict(es=[], en=[])),
 dict(slug=('orar-en-dias-dificiles', 'praying-in-hard-times'), cat='prayer',
      t=('Orar en los días difíciles', 'Praying in Hard Times'),
      d=('Oración 2 de NEWFIRE: cómo oró Jesús en Getsemaní y cómo orar con honestidad y confianza cuando la vida duele (Mateo 26:36-39).',
         'NEWFIRE Prayer 2: how Jesus prayed in Gethsemane, and how to pray with honesty and trust when life hurts (Matthew 26:36-39).'),
      files=dict(es='oracion-2-orar-en-dias-dificiles', en='prayer-2-praying-in-hard-times'),
      study_video=dict(es=('kBkk9huong8', 'Podcast cristiano: El Padre Nuestro, frase por frase (Ep. 001)'),
                       en=('99_6_9KA1Gg', 'Christian Podcast 001: Why is prayer so hard for so many Christians?')),
      videos=dict(es=[], en=[])),
 dict(slug=('orar-sin-desmayar', 'praying-without-giving-up'), cat='prayer',
      t=('Orar sin desmayar', 'Praying Without Giving Up'),
      d=('Oración 3 de NEWFIRE: la viuda que no se rindió ante el juez injusto. Seguir orando con fe cuando la respuesta tarda (Lucas 18:1-8).',
         'NEWFIRE Prayer 3: the widow who would not give up before the unjust judge. Keeping on in prayer with faith when the answer is slow to come (Luke 18:1-8).'),
      files=dict(es='oracion-3-orar-sin-desmayar', en='prayer-3-praying-without-giving-up'),
      study_video=dict(es=('8_lDHS9ha5g', 'Podcast cristiano: ¿Dónde oras tú? El lugar secreto (episodio piloto)'),
                       en=('99_6_9KA1Gg', 'Christian Podcast 001: Why is prayer so hard for so many Christians?')),
      videos=dict(es=[], en=[])),
 dict(slug=("sigueme", "follow-me"), cat="discipleship",
      t=("Sígueme: qué es ser discípulo de Jesús", "Follow Me: What It Means to Be a Disciple of Jesus"),
      d=("Discipulado 1 de NEWFIRE: Jesús llama a Pedro y a Andrés, y nos llama a nosotros a caminar con Él cada día (Mateo 4:18-20).",
         "NEWFIRE Discipleship 1: Jesus calls Peter and Andrew, and He calls us to walk with Him every day (Matthew 4:18-20)."),
      files=dict(es="discipulado-1-sigueme", en="discipleship-1-follow-me"),
      study_video=dict(es=("4mE70HN7BLA", "Jesucristo: Amor, Gracia y Restauración para Empezar de Nuevo"),
                       en=("b640pONPaxY", "Jesus Transforms Your Life: The Power of a Renewed Heart")),
      videos=dict(es=[], en=[])),
 dict(slug=('permanecer-en-jesus', 'abiding-in-jesus'), cat='discipleship',
      t=('Permanecer en Jesús: la vid y las ramas', 'Abiding in Jesus: The Vine and the Branches'),
      d=('Discipulado 2 de NEWFIRE: el secreto para seguir a Jesús cada día es permanecer unidos a Él, como las ramas a la vid (Juan 15:4-5).',
         'NEWFIRE Discipleship 2: the secret to following Jesus every day is staying connected to Him, like branches to the vine (John 15:4-5).'),
      files=dict(es='discipulado-2-permanecer-en-jesus', en='discipleship-2-abide-in-jesus'),
      study_video=dict(es=('caqleLitR4Q', 'La Palabra de Dios en su inicio (audiolibro, capítulo 1)'),
                       en=('8Hgq0_6ne08', 'Jesus Christ Will Take You Deeper… Until He Gets You Home')),
      videos=dict(es=[], en=[])),
 dict(slug=('sobre-la-roca', 'upon-the-rock'), cat='discipleship',
      t=('Sobre la roca: oír y hacer la Palabra', 'Upon the Rock: Hearing and Doing the Word'),
      d=('Discipulado 3 de NEWFIRE: dos casas, la misma tormenta. El discípulo no solo oye las palabras de Jesús, también las hace, y así su casa queda firme (Mateo 7:24-27).',
         'NEWFIRE Discipleship 3: two houses, the same storm. A disciple not only hears the words of Jesus but also does them, and so the house stands firm (Matthew 7:24-27).'),
      files=dict(es='discipulado-3-sobre-la-roca', en='discipleship-3-upon-the-rock'),
      study_video=dict(es=('8zQ2RMmV-6I', 'Probar vs. tentar: la diferencia que cambia tu forma de ver el sufrimiento'),
                       en=('Dj1SEWQjtIw', 'I Shall Not Fear · Psalm 23')),
      videos=dict(es=[], en=[])),
 dict(slug=("ven-y-ve", "come-and-see"), cat="evangelism",
      t=("Ven y ve: compartir a Jesús con sencillez", "Come and See: Sharing Jesus Simply"),
      d=("Evangelismo 1 de NEWFIRE: como Andrés y Felipe, llevar a otros a Jesús con amor y con nuestras propias palabras (Juan 1:40-46).",
         "NEWFIRE Evangelism 1: like Andrew and Philip, bringing others to Jesus with love and in our own words (John 1:40-46)."),
      files=dict(es="evangelismo-1-ven-y-ve", en="evangelism-1-come-and-see"),
      study_video=dict(es=("wcdVyfue6Hc", "El mundo espiritual conquistado por Jesucristo"),
                       en=("m3xC3UVgrbA", "Spiritual World and God Conquering It All")),
      videos=dict(es=[], en=[])),
 dict(slug=('la-oveja-perdida', 'the-lost-sheep'), cat='evangelism',
      t=('La oveja perdida: Dios busca a cada persona', 'The Lost Sheep: God Seeks Every Person'),
      d=('Evangelismo 2 de NEWFIRE: el pastor que deja las noventa y nueve para buscar a la oveja perdida, y cómo buscar con amor a quienes se alejaron (Lucas 15:4-7).',
         'NEWFIRE Evangelism 2: the shepherd who leaves the ninety-nine to find the lost sheep, and how to seek with love those who have drifted away (Luke 15:4-7).'),
      files=dict(es='evangelismo-2-la-oveja-perdida', en='evangelism-2-the-lost-sheep'),
      study_video=dict(es=('FYNC0l9oiYk', 'Senderos de Luz, capítulo 1: Entré a robar y encontré a Jesucristo esperándome'),
                       en=('ZfwvKyWzf0U', 'Paths of Light, Episode 1: The Prayer That Stopped a Robbery')),
      videos=dict(es=[], en=[])),
 dict(slug=('cuentales-lo-que-dios-ha-hecho', 'tell-them-what-god-has-done'), cat='evangelism',
      t=('Cuéntales lo que Dios ha hecho por ti', 'Tell Them What God Has Done for You'),
      d=('Evangelismo 3 de NEWFIRE: Jesús liberó al hombre de Gerasa y lo mandó a su casa a contar lo que el Señor hizo por él. Cómo compartir tu propia historia con sencillez (Marcos 5:19-20).',
         'NEWFIRE Evangelism 3: Jesus set the man of the Gerasenes free and sent him home to tell what the Lord had done for him. How to share your own story simply (Mark 5:19-20).'),
      files=dict(es='evangelismo-3-cuentales-lo-que-dios-ha-hecho', en='evangelism-3-tell-them-what-god-has-done'),
      study_video=dict(es=('4mE70HN7BLA', 'Jesucristo: Amor, Gracia y Restauración para Empezar de Nuevo'),
                       en=('b640pONPaxY', 'Jesus Transforms Your Life: The Power of a Renewed Heart')),
      videos=dict(es=[], en=[])),
 dict(slug=("una-fe-de-generacion-en-generacion", "a-faith-passed-down"), cat="family",
      t=("Una fe que pasa de generación en generación", "A Faith Passed Down Through the Generations"),
      d=("Familia 1 de NEWFIRE: hablar de Dios en casa y dejar una herencia de fe a hijos y nietos (Deuteronomio 6:5-7).",
         "NEWFIRE Family 1: talking about God at home and leaving a legacy of faith to children and grandchildren (Deuteronomy 6:5-7)."),
      files=dict(es="familia-1-una-fe", en="family-1-a-faith-passed-down"),
      study_video=dict(es=("ORkg8CjeUPY", "Del deseo a la generosidad · Job 31:1 y 31"),
                       en=("QIPCyCmN9MA", "From Lust to Generosity · Job 1")),
      videos=dict(es=[], en=[])),
 dict(slug=('el-amor-en-casa', 'love-at-home'), cat='family',
      t=('El amor que se practica en casa', 'Love That Is Lived Out at Home'),
      d=('Familia 2 de NEWFIRE: vestirnos cada día de paciencia, perdón y amor con nuestra familia (Colosenses 3:12-14).',
         'NEWFIRE Family 2: putting on patience, forgiveness, and love with our family every day (Colossians 3:12-14).'),
      files=dict(es='familia-2-el-amor-en-casa', en='family-2-love-at-home'),
      study_video=dict(es=('vurNQDM8_tY', 'Senderos de Luz, capítulo 4: Echó al hijo de su vida y escribió 19 cartas'),
                       en=('USyIMdNjq-Y', 'Paths of Light, Episode 4: The Son He Threw Out… and the 19 Letters He Never Sent')),
      videos=dict(es=[], en=[])),
 dict(slug=('dios-lo-cambio-en-bien', 'god-meant-it-for-good'), cat='family',
      t=('Dios lo cambió en bien: el perdón que sana a la familia', 'God Meant It for Good: Forgiveness That Heals a Family'),
      d=('Familia 3 de NEWFIRE: José perdona a los hermanos que lo vendieron y deja el juicio en manos de Dios. Cómo empezar el camino del perdón cuando la herida viene de casa (Génesis 50:19-21).',
         'NEWFIRE Family 3: Joseph forgives the brothers who sold him and leaves judgment in God’s hands. How to begin the road of forgiveness when the wound comes from home (Genesis 50:19-21).'),
      files=dict(es='familia-3-dios-lo-cambio-en-bien', en='family-3-god-meant-it-for-good'),
      study_video=dict(es=('R4x7aAWjeTM', 'Podcast cristiano 003: ¿Dios te recibe después de fallar? El Padre que corre'),
                       en=('m3BdJZHpAIA', 'Is This You? The Pathology of Resentment: The Older Son · Episode 2')),
      videos=dict(es=[], en=[])),
 dict(slug=("liderar-sirviendo", "leading-by-serving"), cat="leadership",
      t=("Liderar sirviendo: el ejemplo de Jesús", "Leading by Serving: The Example of Jesus"),
      d=("Liderazgo 1 de NEWFIRE: para Jesús, ser grande es servir. Cómo guiar a la familia, la iglesia y los amigos con humildad (Marcos 10:43-45).",
         "NEWFIRE Leadership 1: for Jesus, being great means serving. How to guide family, church, and friends with humility (Mark 10:43-45)."),
      files=dict(es="liderazgo-1-liderar-sirviendo", en="leadership-1-leading-by-serving"),
      study_video=dict(es=("Vx83EuFEIi8", "El código secreto de Miqueas: mundo espiritual (Dios vence en el caos)"),
                       en=("Dj1SEWQjtIw", "I Shall Not Fear · Psalm 23")),
      videos=dict(es=[], en=[])),
 dict(slug=('no-lo-cargues-solo', 'dont-carry-it-alone'), cat='leadership',
      t=('No lo cargues solo: el consejo de Jetro', 'Don’t Carry It Alone: Jethro’s Advice'),
      d=('Liderazgo 2 de NEWFIRE: Moisés estaba por agotarse y Jetro le aconsejó compartir la carga. Pedir ayuda, escuchar consejo y enseñar a otros (Éxodo 18:17-18).',
         'NEWFIRE Leadership 2: Moses was wearing himself out, and Jethro advised him to share the load. Asking for help, listening to counsel, and training others (Exodus 18:17-18).'),
      files=dict(es='liderazgo-2-no-lo-cargues-solo', en='leadership-2-dont-carry-it-alone'),
      study_video=dict(es=('4mE70HN7BLA', 'Jesucristo: Amor, Gracia y Restauración para Empezar de Nuevo'),
                       en=('Dj1SEWQjtIw', 'I Shall Not Fear · Psalm 23')),
      videos=dict(es=[], en=[])),
 dict(slug=('se-fuerte-y-valiente', 'be-strong-and-courageous'), cat='leadership',
      t=('Sé fuerte y valiente: guiar a otros cuando tienes miedo', 'Be Strong and Courageous: Leading Others When You Are Afraid'),
      d=('Liderazgo 3 de NEWFIRE: Moisés murió y a Josué le tocó guiar al pueblo. Dios le dijo: sé fuerte y valiente, porque Yo estaré contigo. Cómo guiar a otros aunque tengas miedo (Josué 1:9).',
         'NEWFIRE Leadership 3: Moses had died, and it was Joshua’s turn to lead the people. God told him: be strong and courageous, for I am with you. How to lead others even when you are afraid (Joshua 1:9).'),
      files=dict(es='liderazgo-3-se-fuerte-y-valiente', en='leadership-3-be-strong-and-courageous'),
      study_video=dict(es=('caqleLitR4Q', 'La Palabra de Dios en su inicio (audiolibro, capítulo 1)'),
                       en=('Dj1SEWQjtIw', 'I Shall Not Fear · Psalm 23')),
      videos=dict(es=[], en=[])),
 dict(slug=("adorar-en-espiritu-y-en-verdad", "worship-in-spirit-and-truth"), cat="worship",
      t=("Adorar en espíritu y en verdad", "Worship in Spirit and Truth"),
      d=("Adoración 1 de NEWFIRE: lo que Jesús le enseñó a la mujer samaritana sobre adorar a Dios con todo el corazón, en todo lugar (Juan 4:23-24).",
         "NEWFIRE Worship 1: what Jesus taught the Samaritan woman about worshiping God with all our heart, in every place (John 4:23-24)."),
      files=dict(es="adoracion-1-en-espiritu-y-en-verdad", en="worship-1-in-spirit-and-truth"),
      study_video=dict(es=("4mE70HN7BLA", "Jesucristo: Amor, Gracia y Restauración para Empezar de Nuevo"),
                       en=("b640pONPaxY", "Jesus Transforms Your Life: The Power of a Renewed Heart")),
      videos=dict(es=[], en=[])),
 dict(slug=('volver-para-dar-gracias', 'returning-to-give-thanks'), cat='worship',
      t=('Volver para dar gracias', 'Returning to Give Thanks'),
      d=('Adoración 2 de NEWFIRE: de diez leprosos sanados, solo uno regresó a dar gracias. La gratitud como parte de la adoración (Lucas 17:15-18).',
         'NEWFIRE Worship 2: of ten lepers healed, only one came back to give thanks. Gratitude as part of worship (Luke 17:15-18).'),
      files=dict(es='adoracion-2-volver-para-dar-gracias', en='worship-2-returning-to-give-thanks'),
      study_video=dict(es=('R4x7aAWjeTM', 'Podcast cristiano 003: ¿Dios te recibe después de fallar? El Padre que corre'),
                       en=('vYMpg9YcfgY', 'Coming Back to God After You Walked Away · Luke 15 · Christian Podcast Ep. 003')),
      videos=dict(es=[], en=[])),
 dict(slug=('hemos-venido-a-adorarle', 'we-have-come-to-worship-him'), cat='worship',
      t=('Hemos venido a adorarle', 'We Have Come to Worship Him'),
      d=('Adoración 3 de NEWFIRE: los magos hicieron un viaje largo para postrarse delante de Jesús. Cómo ponerlo en el centro en Navidad y todo el año (Mateo 2:9-11).',
         'NEWFIRE Worship 3: the wise men made a long journey to bow before Jesus. How to put Him at the center at Christmas and all year long (Matthew 2:9-11).'),
      files=dict(es='adoracion-3-hemos-venido-a-adorarle', en='worship-3-we-have-come-to-worship-him'),
      study_video=dict(es=('wcdVyfue6Hc', 'El mundo espiritual conquistado por Jesucristo'),
                       en=('m3xC3UVgrbA', 'Spiritual World and God Conquering It All')),
      videos=dict(es=[], en=[])),
 dict(slug=("costumbres-del-pueblo-de-dios", "customs-of-gods-people"), cat="study", only="es", costumbres=True,
      t=("Las costumbres del pueblo de Dios", ""),
      d=("Estudio de toda la Biblia: 180 costumbres buenas, malas y mixtas, de los patriarcas al Nuevo Testamento, y cómo pasaron de padres a hijos.", ""),
      files=dict(es="costumbres-del-pueblo-de-dios"),
      study_video=dict(es=("byiXvPs6u4w", "La Biblia a través del tiempo")),
      videos=dict(es=[], en=[])),
 dict(slug=("miqueas", "micah"), cat="study",
      t=("El mensaje de Miqueas", "The Message of Micah"),
      d=("Un recorrido por el libro del profeta Miqueas: el mundo espiritual, la justicia, la misericordia y caminar humildemente con Dios.",
         "A journey through the book of the prophet Micah: the spiritual world, justice, mercy, and walking humbly with God."),
      videos=dict(es=[("wcdVyfue6Hc", "El mundo espiritual conquistado por Jesucristo · Libro de Miqueas"),
                      ("Vx83EuFEIi8", "El código secreto de Miqueas: mundo espiritual (Dios vence en el caos)")],
                  en=[("m3xC3UVgrbA", "Spiritual World and God Conquering It All"),
                      ("s3L2nXmnOdQ", "The Secret Code of Micah: Spiritual World (How God's Radical Mercy Conquers Chaos)")])),
 dict(slug=("job", "job"), cat="study",
      t=("Job: del deseo a la generosidad", "Job: From Lust to Generosity"),
      d=("Lo que el libro de Job nos enseña sobre un corazón limpio y una vida generosa delante de Dios.",
         "What the book of Job teaches us about a clean heart and a generous life before God."),
      videos=dict(es=[("ORkg8CjeUPY", "Del deseo a la generosidad · Job 31:1 y 31")],
                  en=[("QIPCyCmN9MA", "From Lust to Generosity · Job 1")])),
 dict(slug=("el-amor-que-sobrepasa", "the-love-that-surpasses"), cat="series",
      t=("El amor que sobrepasa todo entendimiento", "The Love That Surpasses All Understanding"),
      d=("Serie basada en Efesios 3:19 y Lucas 15: el amor del Padre, el hijo que se fue, el hijo que se quedó y el camino de regreso a casa.",
         "A series from Ephesians 3:19 and Luke 15: the Father's love, the son who left, the son who stayed, and the way back home."),
      videos=dict(es=[], en=[("m3BdJZHpAIA", "Is This You? The Pathology of Resentment: The Older Son · Episode 2"),
                             ("J91kgy2Fnpc", "The Way Back: The Final Restoration · Episode 3")])),
 dict(slug=("salmo-23", "psalm-23"), cat="prayer",
      t=("Salmo 23: El Pastor", "Psalm 23: The Shepherd"),
      d=("Meditación sobre el Señor como nuestro pastor, para descansar y confiar en Él.",
         "A meditation on the Lord as our shepherd, to rest and trust in Him."),
      videos=dict(es=[], en=[("Dj1SEWQjtIw", "I Shall Not Fear · Psalm 23")])),
 dict(slug=("la-biblia-a-traves-del-tiempo", "the-bible-through-time"), cat="study",
      t=("La Biblia a través del tiempo", "The Bible Through Time"),
      d=("Cómo llegó la Biblia hasta nuestras manos: sus idiomas, sus copias y sus traducciones.",
         "How the Bible reached our hands: its languages, its copies, and its translations."),
      videos=dict(es=[("byiXvPs6u4w", "La Biblia a través del tiempo")], en=[])),
 dict(slug=("1-juan", "1-john"), cat="study", ask=True,
      t=("La vida cristiana: 1 Juan", "The Christian Life: 1 John"),
      d=("Estudio escrito de la primera carta de Juan sobre la comunión con Dios, el amor y la seguridad de la salvación.",
         "A written study of John's first letter on fellowship with God, love, and the assurance of salvation."),
      videos=dict(es=[], en=[])),
 dict(slug=("profetas", "prophets"), cat="study", ask=True,
      t=("Profetas: Isaías, Jeremías y Ezequiel", "Prophets: Isaiah, Jeremiah and Ezekiel"),
      d=("Estudios escritos sobre la visión de Isaías 6, Baruc en Jeremías 45 y la gloria de Dios en Ezequiel.",
         "Written studies on Isaiah's vision in chapter 6, Baruch in Jeremiah 45, and God's glory in Ezekiel."),
      videos=dict(es=[], en=[])),
 dict(slug=("bendiciones-obras-y-fe", "blessings-works-and-faith"), cat="series",
      t=("Bendiciones, obras y fe", "Blessings, Works and Faith"),
      d=("Serie basada en el Evangelio de Mateo sobre cómo vemos la bendición de Dios y la fe que se demuestra con obras.",
         "A series from the Gospel of Matthew on how we see God's blessing and a faith shown by works."),
      videos=dict(es=[], en=[])),
 dict(slug=("nahum", "nahum"), cat="study",
      t=("El libro de Nahúm", "The Book of Nahum"),
      d=("La justicia de Dios y su refugio para quienes confían en Él, contados en una narración visual.",
         "God's justice and His refuge for those who trust Him, told as a visual narrative."),
      videos=dict(es=[], en=[])),
 dict(slug=("senderos-de-luz", "paths-of-light"), cat="series",
      t=("Senderos de Luz", "Paths of Light"),
      d=("Serie cristiana de NEWFIRE sobre la familia White y su hijo Isaac, un niño que escucha la voz de Dios. Mira los capítulos en orden, empezando por el 1.",
         "A NEWFIRE Christian series about the White family and their son Isaac, a boy who hears the voice of God. Watch the episodes in order, starting with Episode 1."),
      videos=dict(
       es=[("FYNC0l9oiYk", "Capítulo 1: Entré a robar y encontré a Jesucristo esperándome"),
           ("pLdiMUixmPE", "Capítulo 2: La niña secuestrada de la fábrica de Bayonne"),
           ("Zc7-EvncWkg", "Capítulo 3: El hombre que sigue libre"),
           ("vurNQDM8_tY", "Capítulo 4: Echó a su hijo de su vida… y le escribió 19 cartas")],
       en=[("ZfwvKyWzf0U", "Episode 1: The Prayer That Stopped a Robbery"),
           ("Z8reQHE-NhM", "Episode 2: The Kidnapped Girl at the Bayonne Factory"),
           ("EGjUzyNCmps", "Episode 3: “Why Me, Lord?” A Boy Called Like Samuel"),
           ("USyIMdNjq-Y", "Episode 4: The Son He Threw Out… and the 19 Letters He Never Sent")])),
 dict(slug=("dios-te-ha-visto", "god-has-seen-you"), cat="stories", also=("series",), only="es",
      t=("Dios te ha visto", "God Has Seen You"),
      d=("Historias para leer: un mensajero de Dios visita a una persona que cree que nadie la ve. Episodio 1: La mujer del tianguis.",
         ""),
      story=dict(sub="Historias del Mensajero Daniel",
        eps=[dict(n=1, t="La mujer del tianguis", data="dios-te-ha-visto-ep01", file="dios-te-ha-visto-ep01-la-mujer-del-tianguis",
                  cover="dios-te-ha-visto-ep01-portada.jpg", verse=("Tú eres el Dios de la vista.", "Génesis 16:13"),
                  # Videos cortos (9:16) en YouTube, públicos. La serie tiene 9 partes; agregar aquí las que se vayan publicando.
                  parts=9, shorts=[("aILwRrfWbBw", "Parte 1"), ("p8EgdgxvEkM", "Parte 2"), ("GuBAizXlqPw", "Parte 3"),
                                   ("yDhGEG0A8VI", "Parte 4"), ("OVdfkryIq38", "Parte 5"), ("DO-Tx62xl4Q", "Parte 6"),
                                   ("VNiJdDLKO2M", "Parte 7")])]),
      videos=dict(es=[], en=[])),
 dict(slug=("reflexion-salmo-23", "reflection-psalm-23"), cat="reflections",
      t=("Salmo 23: Jehová es mi pastor", "Psalm 23: The Lord Is My Shepherd"),
      d=("Una historia de 5 minutos sobre el Pastor que nunca nos deja solos, ni siquiera en el valle.",
         "A 5-minute story about the Shepherd who never leaves us alone, not even in the valley."),
      reflection=dict(es=("salmo-23-es", "reflexion-01-salmo-23-es.mp3"), en=("psalm-23-en", "reflection-01-psalm-23-en.mp3")),
      videos=dict(es=[], en=[])),
 dict(slug=("el-forastero-en-casa-de-zacarias", "the-stranger-in-zechariahs-house"), cat="books", book=True,
      t=("El Forastero en Casa de Zacarías", "The Stranger in Zechariah's House"),
      d=("Novela histórica cristiana de Carlos Rulo. Un joven despierta en Judea, diez años antes de Cristo, a la puerta de Zacarías y Elisabet.",
         "A Christian historical novel by Carlos Rulo. A young man wakes up in Judea, ten years before Christ, at the door of Zechariah and Elisabeth."),
      videos=dict(es=[], en=[])),
 dict(slug=("la-voz-que-estremece-los-huesos", "the-voice-that-shakes-the-bones"), cat="books",
      t=("La voz que estremece los huesos", "The Voice That Shakes the Bones"),
      d=("Novela bíblica en tres libros. Libro I: «La promesa que tardó».",
         "A biblical novel in three books. Book I: “The Promise That Tarried”."),
      videos=dict(es=[], en=[])),
]
# Libro destacado: El Forastero (a la venta en Amazon desde el 22 nov 2026).
BOOK = dict(
 es=dict(title="El Forastero en Casa de Zacarías", sub="Gershom: Una novela de los tiempos de Cristo",
   cover="forastero-es.jpg", video="promo-es.mp4", yt="3nqB0s7_Hbw",
   main="https://www.amazon.com/dp/B0HSF4Q2YW",
   eds=[("Tapa blanda", "https://www.amazon.com/dp/B0HSJ2KTLB"), ("Tapa dura", "https://www.amazon.com/dp/B0HSF4Q2YW"), ("Kindle (libro digital)", "https://www.amazon.com/dp/B0HSF86D9Y")],
   desc=["Una noche, a las 2:03 de la mañana, Franco, estudiante de ingeniería, se queda dormido leyendo un versículo que no entiende: «Peregrino soy en tierra ajena».",
         "Despierta en un camino de tierra de Judea, diez años antes de Cristo, frente a la casa de un sacerdote anciano y de su esposa estéril: Zacarías y Elisabet. No habla la lengua. No tiene nombre. No tiene a nadie. Solo sabe algo que no puede decir: lo que está por suceder en esa casa.",
         "Allí aprenderá a trabajar con las manos, a orar, a callar y a esperar. Verá a un anciano quedarse sin voz, a una muchacha de Nazaret llegar por el camino y a un niño crecer mirando el desierto.",
         "Una novela fiel a las Escrituras: imagina en los silencios de la Biblia, sin contradecir jamás lo que la Biblia dice. Cada capítulo termina con una nota del autor que separa lo que ocurrió, lo que es probable y lo que fue imaginado."]),
 en=dict(title="The Stranger in Zechariah's House", sub="Gershom: A Novel of the Time of Christ",
   cover="forastero-en.jpg", video="promo-en.mp4", yt="ueYrdaTZGOI",
   main="https://www.amazon.com/dp/B0HSFV153S",
   eds=[("Paperback", "https://www.amazon.com/dp/B0HSFNQWYW"), ("Hardcover", "https://www.amazon.com/dp/B0HSFV153S"), ("Kindle (ebook)", "https://www.amazon.com/dp/B0HSFT46QZ")],
   desc=["One night, at 2:03 in the morning, Frank, an engineering student, falls asleep reading a verse he does not understand: “I have been a stranger in a strange land.”",
         "He wakes on a dirt road in Judea, ten years before Christ, at the door of an old priest and his barren wife: Zechariah and Elisabeth. He does not speak the language. He has no name. He has no one. He knows only one thing he cannot say: what is about to happen in that house.",
         "There he will learn to work with his hands, to pray, to keep silent, and to wait. He will see an old man lose his voice, a girl from Nazareth come up the road, and a child grow up looking toward the wilderness.",
         "A novel faithful to the Scriptures: it imagines in the silences of the Bible, never against what the Bible says. Each chapter ends with an Author's Note that separates what happened, what is likely, and what was imagined. Scripture quotations are from the King James Version."]),
)

def study_promo(lang):
    """Promo de El Forastero al inicio de cada estudio: capítulo 1 gratis a cambio del correo."""
    es = lang == "es"; B = BOOK[lang]
    R = "{up}" if es else "{up}en/"
    href = R + ("capitulo-gratis/" if es else "free-chapter/")
    return (f'<aside class="promo-book"><img src="{{up}}assets/forastero/{B["cover"]}" alt="{"Portada de" if es else "Cover of"} {e(B["title"])}" width="600" height="900" loading="lazy">'
            f'<div><p class="promo-kicker">{"Novela de NEWFIRE" if es else "A NEWFIRE novel"}</p>'
            f'<p class="promo-title">{e(B["title"])}</p>'
            f'<p>{"¿Te gustaría vivir los días antes de Jesús, en la casa de Zacarías y Elisabet? Lee gratis el primer capítulo." if es else "Would you like to live the days before Jesus, in the house of Zechariah and Elisabeth? Read the first chapter free."}</p>'
            f'<a class="btn btn-gold" href="{href}">📖 {"Leer el capítulo 1 gratis" if es else "Read chapter 1 free"}</a></div></aside>')

def book_block(lang, full=False):
    es = lang == "es"
    B = BOOK[lang]
    paras = B["desc"] if full else B["desc"][:2]
    eds = "".join(f'<a class="ed" href="{u}" target="_blank" rel="noopener">{n} ↗</a>' for n, u in B["eds"])
    more = "" if full else f'<a class="btn btn-light" href="{{root}}{"recursos/el-forastero-en-casa-de-zacarias/" if es else "resources/the-stranger-in-zechariahs-house/"}">{"Leer más sobre el libro" if es else "Read more about the book"}</a>'
    head = "h1" if full else "h2"
    if full:
        promo = f'<div class="wrap promo"><h2>{"Mira el video del libro" if es else "Watch the book trailer"}</h2>' + player(B["yt"], ("Una voz lo llama por un nombre que no es el suyo" if es else "A voice calls him by a name that is not his own"), lang, big=True) + "</div>"
    else:
        promo = (f'<div class="wrap promo"><h2>{"Mira el video del libro" if es else "Watch the book trailer"}</h2>'
                 f'<video controls preload="none" playsinline poster="{{up}}assets/forastero/{B["video"].replace(".mp4", ".jpg")}"><source src="{{up}}assets/forastero/{B["video"]}" type="video/mp4"></video>'
                 f'<p class="vnote">{"Toca el botón ▶ para ver el video (1 minuto)." if es else "Tap the ▶ button to watch the video (1 minute)."}</p></div>')
    return f'''<section class="book band on-dark"><div class="wrap book-grid">
<div class="book-cover"><img src="{{up}}assets/forastero/{B["cover"]}" alt="{"Portada de" if es else "Cover of"} {e(B["title"])}" width="600" height="900"></div>
<div class="book-info"><p class="new-badge">★ {"Nuevo libro · Ya a la venta en Amazon" if es else "New book · Now on Amazon"}</p>
<{head}>{B["title"]}</{head}><p class="book-sub">{B["sub"]}</p><p class="book-author">{"por" if es else "by"} Carlos Rulo</p>
{"".join(f"<p>{x}</p>" for x in paras)}
<div class="actions"><a class="btn btn-gold" href="{B["main"]}" target="_blank" rel="noopener">🛒 {"Comprar en Amazon" if es else "Buy on Amazon"}</a>{more}</div>
<p class="eds-h">{"Elige tu edición:" if es else "Choose your edition:"}</p><div class="eds">{eds}</div>
<p class="ship">{"Se envía a México y a todo el mundo." if es else "Ships to the United States, Mexico and worldwide."}</p></div>
</div>
{promo}</section>'''

# Secciones que explican la novela (debajo de la ficha del libro). Textos tomados del propio libro:
# "Al lector", la primera "Nota del autor", el comienzo del capítulo 1 y "Sobre el autor".
ABOUT = dict(
 es=dict(
  kind_h="Qué clase de libro es",
  kind=["Es una novela, no un estudio bíblico. Cuenta la historia de Franco, un joven de nuestro tiempo que una noche despierta en las montañas de Judea, frente a la casa del sacerdote Zacarías y de su esposa Elisabet.",
        "La historia de Franco es imaginada. La de Zacarías, Elisabet y el hijo que esperan está en el primer capítulo del evangelio de Lucas, y la novela camina detrás de ella sin cambiarle nada."],
  rule_h="La Biblia es primero",
  rule="En esta novela se inventa con una sola regla: solo en los silencios de la Biblia, y nunca contra lo que la Biblia dice. Por eso cada capítulo termina con una «Nota del autor» que separa tres cosas. Así se ve en el capítulo 1:",
  marks=[("Esto ocurrió", "Moisés huyó a la tierra de Madián y a su hijo le puso por nombre Gersom, «porque dijo: Peregrino soy en tierra ajena» (Éxodo 2:15–22)."),
         ("Esto es probable", "El nombre hebreo es Gershom, y el texto lo une con la palabra gēr, «forastero»: el que vive en tierra que no es suya."),
         ("Esto lo imaginé", "Franco, sus amigos de la universidad y la voz que lo llama «Gershom» tres noches seguidas.")],
  rule_note="Las citas bíblicas siguen la Reina-Valera 1909.",
  who_h="Para quién es",
  who=["Para quien ama la Biblia y quiere imaginar cómo era vivir en aquellos días.", "Para quien alguna vez se ha sentido forastero.", "Para regalar a alguien que disfruta una buena historia de fe."],
  reader_h="Del autor, al lector",
  reader=["Alguna vez, en una plática entre amigos, alguien ha dicho: «Me habría gustado vivir en los tiempos de Cristo». Lo decimos con el corazón, pero casi nunca nos detenemos a pensar lo que eso significaría: llegar a una tierra extraña sin lengua, sin dinero, sin nombre y sin nadie que nos conozca. Llegar como forasteros.",
          "Es una novela, y en ella se inventa. Pero se inventa con una regla: solo en los silencios de la Biblia, y nunca contra lo que la Biblia dice. La Palabra es primero; la novela solo camina detrás de ella.",
          "Si al terminar este libro sientes deseos de abrir tu Biblia y leer tú mismo el primer capítulo de Lucas, este forastero habrá cumplido su propósito."],
  reader_by="Carlos Rulo, en «Al lector»",
  start_h="Lee el comienzo", start_sub="Capítulo 1 · Gershom, Gershom",
  start=["La primera vez que oyó la voz, Franco pensó que era el vecino.",
         "Abrió los ojos en la oscuridad del cuarto y se quedó quieto, escuchando. El aire acondicionado zumbaba junto a la ventana. En algún lugar del edificio una tubería golpeó dos veces. Nada más.",
         "Pero alguien había dicho un nombre. Estaba seguro. Una voz clara, sin prisa, muy cerca, como si quien hablaba estuviera sentado en la orilla de la cama.",
         "—Gershom… Gershom…"],
  start_more="La historia sigue en el libro.",
  faq_h="Preguntas frecuentes",
  faq=[("¿Es fiel a la Biblia?", "Sí. Lo que la Biblia cuenta se respeta tal como está escrito. Lo que la novela imagina ocurre solo donde la Biblia guarda silencio, y la «Nota del autor» de cada capítulo te dice con claridad qué es cada cosa."),
       ("¿Qué versión de la Biblia usa?", "La Reina-Valera 1909 en la edición en español y la King James Version en la edición en inglés."),
       ("¿Está en inglés?", "Sí. Se llama “The Stranger in Zechariah’s House”. Toca el botón «English», arriba de esta página, para verla."),
       ("¿En qué formatos se consigue?", "En tapa blanda, tapa dura y Kindle (libro digital), en Amazon."),
       ("¿Habrá audiolibro?", "Lo estamos preparando. Lo anunciaremos aquí cuando esté listo.")],
  author_h="Sobre el autor",
  author=["Carlos Rulo es cristiano desde la década de los ochenta. Confiesa que ha descansado en pastos verdes y ha pasado por el desierto, en un recorrido que lo ha traído hasta aquí: hoy es el creador de NEWFIRE, donde cuenta historias de fe en situaciones de la vida diaria.",
          "La historia de este libro la llevaba en el corazón, con esperanza, mucho antes de escribirla. La imagen de estar frente a Jesucristo, en su tierra, se le quedó grabada, y muchas veces, como a Franco, lo despertó a las dos de la mañana."],
  buy_h="Empieza a leerla hoy"),
 en=dict(
  kind_h="What kind of book it is",
  kind=["It is a novel, not a Bible study. It tells the story of Frank, a young man of our own time who wakes up one night in the hill country of Judea, in front of the house of the priest Zechariah and his wife Elisabeth.",
        "Frank’s story is imagined. The story of Zechariah, Elisabeth and the son they are waiting for is in the first chapter of the Gospel of Luke, and the novel walks behind it without changing anything."],
  rule_h="The Bible comes first",
  rule="In this novel things are imagined by one rule: only in the silences of the Bible, and never against what the Bible says. That is why each chapter ends with an “Author’s Note” that separates three things. This is how it looks in chapter 1:",
  marks=[("This happened", "Moses fled to the land of Midian and called his son Gershom, “for he said, I have been a stranger in a strange land” (Exodus 2:15–22)."),
         ("This is likely", "The Hebrew name is Gershom, and the text ties it to the word gēr, “stranger”: one who lives in a land that is not his own."),
         ("This I imagined", "Frank, his college friends, and the voice calling “Gershom” three nights in a row.")],
  rule_note="Scripture quotations follow the King James Version.",
  who_h="Who it is for",
  who=["For those who love the Bible and want to imagine what it was like to live in those days.", "For anyone who has ever felt like a stranger.", "As a gift for someone who enjoys a good story of faith."],
  reader_h="From the author, to the reader",
  reader=["At some time, in a conversation among friends, someone has said: “I would have liked to live in the time of Christ.” We say it from the heart, but we almost never stop to think what that would mean: to arrive in a strange land without the language, without money, without a name, and without anyone who knows us. To arrive as strangers.",
          "It is a novel, and in it things are imagined. But they are imagined by one rule: only in the silences of the Bible, and never against what the Bible says. The Word comes first; the novel only walks behind it.",
          "If, when you finish this book, you feel the desire to open your Bible and read the first chapter of Luke for yourself, this stranger will have fulfilled his purpose."],
  reader_by="Carlos Rulo, in “To the Reader”",
  start_h="Read the beginning", start_sub="Chapter 1 · Gershom, Gershom",
  start=["The first time he heard the voice, Frank thought it was the neighbor.",
         "He opened his eyes in the darkness of his room and lay still, listening. The air conditioner hummed by the window. Somewhere in the building a pipe knocked twice. Nothing else.",
         "But someone had said a name. He was sure of it."],
  start_more="The story continues in the book.",
  faq_h="Frequently asked questions",
  faq=[("Is it faithful to the Bible?", "Yes. What the Bible tells is respected just as it is written. What the novel imagines happens only where the Bible is silent, and the “Author’s Note” in each chapter tells you plainly which is which."),
       ("Which Bible version does it use?", "The King James Version in the English edition and the Reina-Valera 1909 in the Spanish edition."),
       ("Is it available in Spanish?", "Yes. It is called «El Forastero en Casa de Zacarías». Tap the “Español” button at the top of this page to see it."),
       ("Which formats can I get?", "Paperback, hardcover and Kindle (ebook), on Amazon."),
       ("Will there be an audiobook?", "We are preparing it. We will announce it here when it is ready.")],
  author_h="About the author",
  author=["Carlos Rulo has been a Christian since the 1980s. He confesses that he has rested in green pastures and has passed through the wilderness, on a journey that has brought him here: today he is the creator of NEWFIRE, where he tells stories of faith in the situations of daily life.",
          "He carried the story of this book in his heart, with hope, long before he wrote it. The image of standing before Jesus Christ, in his own land, stayed fixed in him, and many times, as with Frank, it woke him at two in the morning."],
  buy_h="Start reading it today"),
)

def book_about(lang):
    es = lang == "es"; A = ABOUT[lang]; B = BOOK[lang]
    ps = lambda xs: "".join(f"<p>{x}</p>" for x in xs)
    marks = "".join(f'<li><strong>{a}.</strong> {b}</li>' for a, b in A["marks"])
    who = "".join(f"<li>{x}</li>" for x in A["who"])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in A["faq"])
    voz = "{root}" + ("recursos/la-voz-que-estremece-los-huesos/" if es else "resources/the-voice-that-shakes-the-bones/")
    nxt = (f'<p>Es autor de la trilogía <a href="{voz}">«La Voz que Estremece los Huesos»</a>, que narra el recorrido de la Palabra de Dios a través de los siglos.</p>' if es else
           f'<p>He is the author of the trilogy <a href="{voz}">The Voice That Shakes the Bones</a>, which tells the journey of the Word of God through the centuries.</p>')
    eds = "".join(f'<a class="ed" href="{u}" target="_blank" rel="noopener">{n} ↗</a>' for n, u in B["eds"])
    return f"""<section class="about-book"><div class="wrap narrow">
<h2>{A["kind_h"]}</h2>{ps(A["kind"])}
<h2>{A["rule_h"]}</h2><p>{A["rule"]}</p><ul class="marks">{marks}</ul><p class="small-note">{A["rule_note"]}</p>
<h2>{A["who_h"]}</h2><ul class="who">{who}</ul>
</div></section>
<section class="verse light reader"><div class="wrap narrow"><h2>{A["reader_h"]}</h2>{ps(A["reader"])}<p class="by">{A["reader_by"]}</p></div></section>
<section class="about-book"><div class="wrap narrow">
<h2>{A["start_h"]}</h2><div class="excerpt"><p class="eyebrow">{A["start_sub"]}</p>{ps(A["start"])}<p class="more">{A["start_more"]}</p></div>
<h2>{A["faq_h"]}</h2><div class="faq">{faq}</div>
<h2>{A["author_h"]}</h2>{ps(A["author"])}{nxt}
</div></section>
<section class="band on-dark buy-again"><div class="wrap center"><h2>{A["buy_h"]}</h2>
<div class="actions"><a class="btn btn-gold" href="{B["main"]}" target="_blank" rel="noopener">🛒 {"Comprar en Amazon" if es else "Buy on Amazon"}</a></div>
<div class="eds">{eds}</div></div></section>"""

def chapter_form(lang, big=False):
    """Casilla para recibir gratis el capítulo 1 por correo (Brevo)."""
    es = lang == "es"; B = BOOK[lang]
    priv = "{root}" + ("privacidad/" if es else "privacy/")
    h = "h1" if big else "h2"
    return f"""<section class="chapter band" id="{"capitulo-gratis" if es else "free-chapter"}"><div class="wrap chapter-grid">
<div class="chapter-cover"><img src="{{up}}assets/forastero/{B["cover"]}" alt="{"Portada de" if es else "Cover of"} {e(B["title"])}" width="600" height="900" loading="lazy"></div>
<div><p class="eyebrow">{"Gratis" if es else "Free"}</p><{h}>{"Lee gratis el primer capítulo" if es else "Read the first chapter free"}</{h}>
<p class="lead">{"Escribe tu correo y te lo enviamos en un momento. Es el capítulo 1 completo de" if es else "Enter your email and we will send it right away. It is the complete chapter 1 of"} «{B["title"]}»{"." if es else "."}</p>
<form class="chform" action="{BREVO_FORM[lang]}" method="POST" data-ok="{"¡Listo! Te lo enviamos: llega en uno o dos minutos, de parte de NEWFIRE. Si no lo ves en tu bandeja principal, búscalo en «Promociones» (Gmail), «Otros» (Outlook) o en correo no deseado." if es else "Done! We sent it: it arrives in a minute or two, from NEWFIRE. If you do not see it in your main inbox, look in “Promotions” (Gmail), “Other” (Outlook) or your spam folder."}" data-err="{"No se pudo enviar. Revisa tu correo e inténtalo de nuevo, o escríbenos a info@newfire.mx." if es else "It could not be sent. Check your email and try again, or write to info@newfire.mx."}">
<label for="chmail-{lang}{"-b" if big else ""}">{"Tu correo electrónico" if es else "Your email address"}</label>
<div class="chrow"><input id="chmail-{lang}{"-b" if big else ""}" type="email" name="EMAIL" autocomplete="email" required placeholder="{"nombre@correo.com" if es else "name@email.com"}">
<button class="btn btn-flame" type="submit">{"Enviarme el capítulo" if es else "Send me the chapter"}</button></div>
<input type="text" name="email_address_check" value="" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="locale" value="{lang}"><input type="hidden" name="html_type" value="simple">
<p class="note" role="status"></p>
<p class="fine">{"Al enviar aceptas recibir el capítulo y, de vez en cuando, noticias de nuestros libros. Puedes darte de baja cuando quieras." if es else "By sending you agree to receive the chapter and, from time to time, news about our books. You can unsubscribe at any time."} <a href="{priv}">{"Aviso de privacidad" if es else "Privacy notice"}</a>.</p>
</form></div>
</div></section>"""

PRIVACY = dict(
 es=("Aviso de privacidad", "Cómo cuidamos tus datos en newfire.mx.", [
  ("Quién es responsable", ["NEWFIRE es un proyecto de Carlos Rulo, con sede en Tijuana, Baja California, México. Para cualquier asunto sobre tus datos escríbenos a <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a>."]),
  ("Qué datos recibimos", ["<strong>Tu correo electrónico</strong>, solo si tú lo escribes en el formulario para recibir el primer capítulo de una novela.",
                           "<strong>Lo que nos escribas</strong> (nombre, correo, teléfono y mensaje), solo si usas el formulario de contacto o nos mandas un correo.",
                           "<strong>Datos de visita</strong>: qué páginas se abren, desde qué sitio llega la visita, el país y el tipo de dispositivo. Nos sirven para saber cuánta gente nos visita; no usamos esos datos para identificarte por tu nombre."]),
  ("Para qué los usamos", ["Para enviarte el capítulo que pediste.", "Para escribirte, de vez en cuando, con noticias de nuestros libros y contenidos.", "Para responder tus mensajes.", "Para saber qué páginas son útiles y mejorar el sitio."]),
  ("Con quién los compartimos", ["No vendemos ni rentamos tus datos. Solo los manejan los servicios que usamos para trabajar: <strong>Brevo</strong> (envío de correos), <strong>Metricool</strong> (medición de visitas), <strong>GitHub Pages</strong> (donde está alojado el sitio) y <strong>YouTube</strong> (cuando reproduces un video). Cada uno trata los datos según sus propias políticas de privacidad."]),
  ("Cómo darte de baja", ["Cada correo que enviamos trae al final un enlace para darte de baja con un clic. También puedes pedirlo en cualquier momento a <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a>."]),
  ("Tus derechos", ["Puedes pedirnos ver, corregir o borrar tus datos, u oponerte a que los usemos (derechos de acceso, rectificación, cancelación y oposición). Escríbenos a <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a> y te responderemos."]),
  ("Cambios a este aviso", ["Si cambiamos este aviso, publicaremos aquí la versión nueva. Última actualización: diciembre de 2026."])]),
 en=("Privacy notice", "How we care for your data at newfire.mx.", [
  ("Who is responsible", ["NEWFIRE is a project of Carlos Rulo, based in Tijuana, Baja California, Mexico. For any matter about your data, write to us at <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a>."]),
  ("What data we receive", ["<strong>Your email address</strong>, only if you type it in the form to receive the first chapter of a novel.",
                            "<strong>What you write to us</strong> (name, email, phone and message), only if you use the contact form or send us an email.",
                            "<strong>Visit data</strong>: which pages are opened, which site the visit comes from, the country and the type of device. It helps us know how many people visit us; we do not use that data to identify you by name."]),
  ("What we use it for", ["To send you the chapter you asked for.", "To write to you, from time to time, with news about our books and content.", "To answer your messages.", "To know which pages are useful and improve the site."]),
  ("Who we share it with", ["We do not sell or rent your data. It is handled only by the services we use to work: <strong>Brevo</strong> (sending emails), <strong>Metricool</strong> (measuring visits), <strong>GitHub Pages</strong> (where the site is hosted) and <strong>YouTube</strong> (when you play a video). Each one handles data under its own privacy policy."]),
  ("How to unsubscribe", ["Every email we send has a link at the bottom to unsubscribe with one click. You can also ask at any time at <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a>."]),
  ("Your rights", ["You can ask us to see, correct or delete your data, or object to our using it. Write to us at <a href=\"mailto:info@newfire.mx\">info@newfire.mx</a> and we will reply."]),
  ("Changes to this notice", ["If we change this notice, we will publish the new version here. Last updated: December 2026."])]),
)

# ---------------- Podcast ----------------
# Ícono genérico de ondas de sonido (no es el logo oficial de Spotify).
WAVES = '<svg class="waves" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.5c5.5-2 11-1.5 16 1.2" /><path d="M5 12.3c4.6-1.5 9.2-1.1 13.2 1" /><path d="M6 16c3.7-1.1 7.3-.8 10.4.8" /></svg>'

# Links tomados de los paquetes de publicación (OneDrive NEWFIRE Mx\Podcast\EPS 00X).
POD = dict(
 es=dict(name="En Secreto y Sin Secretos", hosts="Podcast cristiano con Gloria y Gabriel",
   desc="Conversaciones honestas sobre la fe, la oración y la vida diaria, con la Biblia en la mano. Cada episodio trae historias reales, preguntas que a veces nos da pena hacer y un reto para la semana.",
   spotify_id="0bxcXFDBAaKkMfTqR5Rzr1",
   amazon="https://music.amazon.com/podcasts/ecc55a5f-9e85-41d8-b6c1-a9aa6d085189/en-secreto-y-sin-secretos-podcast-cristiano",
   eps=[dict(n="003", t="El Padre que corre", ref="Lucas 15", yt="R4x7aAWjeTM", sp="",
             d="¿Dios te recibe después de fallar? Un hijo que se fue lejos, regresó con un discurso ensayado... y un papá que no lo dejó terminar."),
        dict(n="002", t="¿Dónde estás tú?", ref="Génesis 3", yt="", sp="https://open.spotify.com/episode/5dqIs2VwtFR6zntH7DO2it",
             d="La primera vez que alguien se escondió de Dios... y la primera vez que Dios salió a buscarlo."),
        dict(n="001", t="El Padre Nuestro, frase por frase", ref="Mateo 6:9-13", yt="kBkk9huong8", sp="https://open.spotify.com/episode/3cnnU0VUdxqAFtkvkUSZXR",
             d="Gloria y Gabriel recorren la oración que Jesús nos enseñó y te dejan un reto de 7 días."),
        dict(n="piloto", t="¿Dónde oras tú? El lugar secreto", ref="", yt="8_lDHS9ha5g", sp="",
             d="El episodio piloto de En Secreto y Sin Secretos, sobre el lugar secreto de oración.",
             shorts=["MHyCtCW11nA", "hwZSMJqvd9g", "ixI-dDXEnkI", "jXp7LzqsOFA", "0Xd_OiDCTs0"])]),
 en=dict(name="In Secret and Secretless", hosts="A Christian podcast with Gloria & Gabriel",
   desc="Honest conversations about faith, prayer, and everyday life, with the Bible in hand. Each episode brings real stories, the questions we are sometimes embarrassed to ask, and a challenge for the week.",
   spotify_id="0T1GBDfQWsaKNSfPgv93mE", amazon="",
   eps=[dict(n="003", t="The Father Who Runs", ref="Luke 15", yt="vYMpg9YcfgY", sp="",
             d="Coming back to God after you walked away: a son who left, came home with a rehearsed speech... and a father who would not let him finish."),
        dict(n="002", t="Where are you?", ref="Genesis 3", yt="JPJyu3tM054", sp="",
             d="The first time anyone hid from God... and the first time God went looking for someone."),
        dict(n="001", t="The Lord's Prayer, Line by Line", ref="Matthew 6:9-13", yt="99_6_9KA1Gg", sp="",
             d="Why is prayer so hard for so many Christians? Gloria & Gabriel walk through the prayer Jesus taught us, with a 7-day challenge.",
             shorts=["eWVn3Iph-6I", "8_8zrRSNM0I", "oH2OMIl_KwE", "UCWydfVSfNM", "E9MLTQCswt4", "2H0nOwSQ1l8"])])
)

def pod_buttons(lang):
    es = lang == "es"; P = POD[lang]
    b = f'<a class="btn btn-spotify" href="https://open.spotify.com/show/{P["spotify_id"]}" target="_blank" rel="noopener">{WAVES} {"Escuchar en Spotify" if es else "Listen on Spotify"}</a>'
    if P["amazon"]:
        b += f'<a class="btn btn-light" href="{P["amazon"]}" target="_blank" rel="noopener">{"Escuchar en Amazon Music" if es else "Listen on Amazon Music"}</a>'
    return f'<div class="actions">{b}</div>'

def pod_home(lang):
    es = lang == "es"; P = POD[lang]
    ep = next((x for x in P["eps"] if x["yt"]), None)
    ep_label = "Episodio" if es else "Episode"
    vid = player(ep["yt"], f'{ep_label} {ep["n"]} · {ep["t"]}', lang) if ep else ""
    return (f'<section class="pod-sec band on-dark"><div class="wrap split">'
            f'<div><p class="eyebrow">🎙️ Podcast NewFire</p><h2>{P["name"]}</h2><p class="pod-hosts">{P["hosts"]}</p><p>{P["desc"]}</p>{pod_buttons(lang)}'
            f'<p class="more-row"><a class="btn btn-gold" href="{{root}}podcast/">{"Ver todos los episodios" if es else "See all episodes"} →</a></p></div>'
            f'<div>{vid}</div></div></section>')

def feature_strip(lang):
    """Franja del inicio: libro El Forastero y podcast, lado a lado, en dos tarjetas iguales."""
    es = lang == "es"; B = BOOK[lang]; P = POD[lang]
    book_url = "{root}" + ("recursos/el-forastero-en-casa-de-zacarias/" if es else "resources/the-stranger-in-zechariahs-house/")
    ep = next((x for x in P["eps"] if x["yt"]), None)
    ep_label = "Episodio" if es else "Episode"
    vid = player(ep["yt"], f'{ep_label} {ep["n"]} · {ep["t"]}', lang) if ep else ""
    amz = (f'<a class="btn btn-light" href="{P["amazon"]}" target="_blank" rel="noopener">{"Escuchar en Amazon Music" if es else "Listen on Amazon Music"}</a>' if P["amazon"] else "")
    book = f'''<article class="fcard">
<p class="eyebrow">📖 {"Nuevo libro · Ya a la venta" if es else "New book · Now available"}</p>
<div class="fhead"><img class="fcover" src="{{up}}assets/forastero/{B["cover"]}" alt="{"Portada de" if es else "Cover of"} {e(B["title"])}" width="600" height="900">
<div><h2>{B["title"]}</h2><p class="fsub">{B["sub"]}</p><p class="fby">{"por" if es else "by"} Carlos Rulo</p></div></div>
<p class="fdesc">{"Un joven despierta en Judea, diez años antes de Cristo, a la puerta de Zacarías y Elisabet. Una novela fiel a las Escrituras." if es else "A young man wakes up in Judea, ten years before Christ, at the door of Zechariah and Elisabeth. A novel faithful to the Scriptures."}</p>
<figure class="vcard"><figcaption>{"Video del libro (1 minuto)" if es else "Book trailer (1 minute)"}</figcaption>
<video controls preload="none" playsinline poster="{{up}}assets/forastero/{B["video"].replace(".mp4", ".jpg")}"><source src="{{up}}assets/forastero/{B["video"]}" type="video/mp4"></video></figure>
<div class="fbtns"><a class="btn btn-gold" href="{B["main"]}" target="_blank" rel="noopener">🛒 {"Comprar en Amazon" if es else "Buy on Amazon"}</a>
<a class="btn btn-light" href="{book_url}">{"Leer más sobre el libro" if es else "Read more about the book"}</a></div></article>'''
    pod = f'''<article class="fcard">
<p class="eyebrow">🎙️ Podcast NewFire</p>
<div class="fhead"><div><h2>{P["name"]}</h2><p class="fsub">{P["hosts"]}</p></div></div>
<p class="fdesc">{P["desc"].split(". ")[0]}.</p>
{vid}
<div class="fbtns"><a class="btn btn-spotify" href="https://open.spotify.com/show/{P["spotify_id"]}" target="_blank" rel="noopener">{WAVES} {"Escuchar en Spotify" if es else "Listen on Spotify"}</a>{amz}
<a class="btn btn-gold" href="{{root}}podcast/">{"Ver todos los episodios" if es else "See all episodes"} →</a></div></article>'''
    return f'<section class="feature band on-dark"><div class="wrap"><h2 class="center fh2">{"Lo nuevo de NewFire" if es else "New from NewFire"}</h2><div class="fgrid">{book}{pod}</div></div></section>'

def pod_page(lang):
    es = lang == "es"; P = POD[lang]
    ep_label = "Episodio" if es else "Episode"
    body = hero("hero-home.jpg", "🎙️ Podcast", P["name"], P["hosts"] + ". " + P["desc"])
    body += f'<section><div class="wrap narrow">{pod_buttons(lang)}'
    body += (f'<h2 class="pod-h">{"Escúchalo aquí mismo" if es else "Listen right here"}</h2>'
             f'<iframe class="sp-embed" src="https://open.spotify.com/embed/show/{P["spotify_id"]}?theme=0" loading="lazy" '
             f'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" title="{e(P["name"])} – Spotify"></iframe>'
             f'<p class="hint">{"Toca ▶ junto al episodio que quieras escuchar." if es else "Tap ▶ next to the episode you want to hear."}</p>')
    body += f'<h2 class="pod-h">{"Episodios" if es else "Episodes"}</h2>'
    for x in P["eps"]:
        body += f'<article class="ep"><p class="ep-n">{ep_label} {x["n"]}{(" · " + x["ref"]) if x["ref"] else ""}</p><h3>{x["t"]}</h3><p>{x["d"]}</p>'
        if x["yt"]:
            body += player(x["yt"], f'{ep_label} {x["n"]} · {x["t"]}', lang)
        if x.get("shorts"):
            body += f'<h4 class="sh-h">📱 {"Videos cortos para el celular" if es else "Short videos for your phone"}</h4><div class="shorts">'
            body += "".join(f'<div class="video short" data-id="{sid}" data-title="{e(x["t"])} – Short"><button type="button" style="background-image:url(https://i.ytimg.com/vi/{sid}/hqdefault.jpg)"><span class="play"><span aria-hidden="true">▶</span></span></button></div>' for sid in x["shorts"])
            body += '</div>'
        if x["sp"]:
            body += f'<p class="more-row"><a class="btn btn-spotify" href="{x["sp"]}" target="_blank" rel="noopener">{WAVES} {"Escuchar este episodio en Spotify" if es else "Listen to this episode on Spotify"}</a></p>'
        body += '</article>'
    body += '</div></section>'
    return body

# Plataformas de NEWFIRE (menú desplegable de Videos)
PLATFORMS = [
    ("▶ YouTube", "https://www.youtube.com/channel/UCeaWJb0HOuas8rr6fh6_PMw"),
    ("♪ TikTok", "https://www.tiktok.com/@newfiremx"),
    ("◎ Instagram", "https://www.instagram.com/newfire18/"),
    ("f Facebook", "https://www.facebook.com/1369848839549562"),
    ("P Pinterest", "https://www.pinterest.com/newfire0118/"),
    ("🎧 Spotify (podcast)", "https://open.spotify.com/show/0bxcXFDBAaKkMfTqR5Rzr1"),
]
# ---------------- Pines de Pinterest ----------------
PINTEREST_URL = "https://www.pinterest.com/newfire0118/"  # perfil de NEWFIRE en Pinterest; vacío = no se muestra el botón
def pins(lang):
    """Todos los pines (pines/plan.json) de ese idioma, en orden de fecha, con miniaturas ligeras."""
    plan = json.load(open("pines/plan.json", encoding="utf-8"))
    items = plan["items"]
    if isinstance(items, str):
        import ast; items = ast.literal_eval(items)
    sel = sorted((x for x in items if x["lang"] == lang.upper()), key=lambda x: (x["date"], x["time"]))
    os.makedirs("assets/pines", exist_ok=True)
    out = []
    for x in sel:
        th = "assets/pines/" + x["file"]
        if not os.path.exists(th):
            im = Image.open("pines/" + x["file"]).convert("RGB"); im.thumbnail((600, 900)); im.save(th, quality=82, optimize=True)
        t, _, ref = x["title"].partition("|")
        out.append(dict(f=x["file"], t=t.strip(), r=ref.strip()))
    return out

def pins_block(lang):
    """Pin del día: cambia solo cada día (lo elige site.js con la fecha de quien visita)."""
    es = lang == "es"
    P = pins(lang)
    if not P: return ""
    day = (datetime.date.today() - datetime.date(1970, 1, 1)).days
    x = P[day % len(P)]
    btn = f'<a class="btn btn-outline" href="{PINTEREST_URL}" target="_blank" rel="noopener">{"Ver más en Pinterest" if es else "See more on Pinterest"} ↗</a>' if PINTEREST_URL else ""
    data = e(json.dumps(P, ensure_ascii=False))
    return (f'<section class="pins-sec alt" data-pins="{data}" data-base="{{up}}"><div class="wrap pod-grid">'
            f'<a class="pin-day" href="{{up}}pines/{x["f"]}" target="_blank" rel="noopener"><img src="{{up}}assets/pines/{x["f"]}" alt="{e(x["t"])}" width="600" height="900" loading="lazy"></a>'
            f'<div><p class="eyebrow">📌 {"Imagen del día" if es else "Image of the day"} · <span class="pin-date"></span></p>'
            f'<h2 class="pin-t">{x["t"]}</h2><p class="pin-r">{x["r"]}</p>'
            f'<p>{"Cada día te compartimos una imagen nueva con un versículo o una oración. Guárdala o envíasela a alguien que la necesite." if es else "Every day we share a new image with a verse or a prayer. Save it or send it to someone who needs it."}</p>'
            f'<div class="actions"><a class="btn btn-flame pin-big" href="{{up}}pines/{x["f"]}" target="_blank" rel="noopener">🔍 {"Ver en grande" if es else "See full size"}</a>{btn}</div>'
            f'<p class="pin-note">{"Mañana habrá una imagen nueva." if es else "Tomorrow there will be a new image."}</p></div></div></section>')

# NEXUS: serie que viene en 2027. Tráiler en YouTube: pon aquí el id del video PÚBLICO de cada idioma.
# Mientras "yt" esté vacío se muestra la portada del tráiler con el aviso "muy pronto".
NEXUS = dict(
 es=dict(yt="du5Wbp1tXLg", thumb="nexus-trailer-es.jpg", title="NEXUS · La serie", sub="Cristianismo en el siglo 28",
         kicker="Nueva serie en video · Viene en 2027", vtitle="NEXUS · Tráiler oficial: El Anticristo en el siglo 28",
         desc=["Siglo 28. NEXUS lo vigila todo, y sin su marca no existes. Quien sigue a Cristo es perseguido, encarcelado, eliminado.",
               "Pero la Palabra sigue viva, y una resistencia se reúne en secreto. ¿Triunfará la Palabra?"]),
 en=dict(yt="", thumb="nexus-trailer-en.jpg", title="NEXUS · The Series", sub="Christianity in the 28th century",
         kicker="New video series · Coming in 2027", vtitle="NEXUS: The Mask Is Off · Trailer",
         desc=["The 28th century. NEXUS watches everything, and without its mark you do not exist. Whoever follows Christ is hunted, imprisoned, eliminated.",
               "But the Word is still alive, and a resistance gathers in secret. Will the Word prevail?"]),
)

def nexus_block(lang):
    """Anuncio de NEXUS (viene en 2027) con su tráiler. Va en el inicio y en Recursos > Series en video."""
    es = lang == "es"; N = NEXUS[lang]
    if N["yt"]:
        vid = player(N["yt"], N["vtitle"], lang, big=True)
    else:
        vid = (f'<figure class="vcard big"><figcaption>{e(N["vtitle"])}</figcaption>'
               f'<img class="nx-thumb" src="{{up}}assets/nexus/{N["thumb"]}" alt="{e(N["vtitle"])}" width="1280" height="720" loading="lazy">'
               f'<p class="vnote">{"El tráiler llega muy pronto aquí." if es else "The trailer is coming here very soon."}</p></figure>')
    return (f'<section class="nexus band on-dark" id="nexus"><div class="wrap split">'
            f'<div><p class="eyebrow">🎬 {N["kicker"]}</p><h2>{N["title"]}</h2><p class="nx-sub">{N["sub"]}</p>'
            f'{"".join(f"<p>{x}</p>" for x in N["desc"])}'
            f'<p class="nx-date">{"Espérala en 2027" if es else "Coming in 2027"}</p></div>'
            f'<div>{vid}</div></div></section>')

# Videos que no pertenecen (todavía) a un recurso.
EXTRA_VIDEOS = dict(
 es=[("4mE70HN7BLA", "Jesucristo: amor, gracia y restauración para empezar de nuevo"),
     ("8zQ2RMmV-6I", "Probar vs. tentar: la diferencia que cambia tu forma de ver el sufrimiento")],
 en=[("b640pONPaxY", "Jesus Transforms Your Life: The Power of a Renewed Heart"),
     ("8Hgq0_6ne08", "Jesus Christ Will Take You Deeper… Until He Gets You Home"),
     ("JbKfhcb32gI", "Under Attack Since the Beginning of Time")],
)
# Fuera de la página (privados): AsZiwNq1xS4, Ogd8CFAMshw, TB4DDhWM-UQ

CATS = [("study", ("Estudios bíblicos", "Bible Studies"), ("estudios", "studies"), "📖"),
        ("series", ("Series en video", "Video Series"), ("series", "series"), "🎬"),
        ("stories", ("Historias para leer", "Stories to Read"), ("historias", "stories"), "✨"),
        ("reflections", ("Reflexiones", "Reflections"), ("reflexiones", "reflections"), "🕊️"),
        ("prayer", ("Oración", "Prayer"), ("oracion", "prayer"), "🙏"),
        ("discipleship", ("Discipulado", "Discipleship"), ("discipulado", "discipleship"), "👣"),
        ("evangelism", ("Evangelismo", "Evangelism"), ("evangelismo", "evangelism"), "📣"),
        ("family", ("Familia", "Family"), ("familia", "family"), "🏠"),
        ("leadership", ("Liderazgo", "Leadership"), ("liderazgo", "leadership"), "🧭"),
        ("worship", ("Adoración", "Worship"), ("adoracion", "worship"), "🎵"),
        ("books", ("Libros", "Books"), ("libros", "books"), "📚")]

def i(lang): return 0 if lang == "es" else 1

def status(r, lang):
    if r.get("only") and r["only"] != lang: return "hidden"
    if r.get("story"): return "story"
    if r.get("reflection"): return "reflection" if os.path.exists("assets/reflexiones/" + r["reflection"][lang][1]) else "soon"
    if r.get("book"): return "book"
    if r["videos"][lang]: return "video"
    if r.get("files"): return "files"
    if r.get("ask"): return "ask"
    return "soon"

def e(s): return html.escape(s, quote=True)

# ---------------- Plantilla ----------------
def write(lang, path_es, path_en, nav_idx, title, desc, body, noindex=False):
    """path_es / path_en: ruta de la página en cada idioma, p. ej. 'recursos/miqueas/' y 'en/resources/micah/'."""
    L = T[lang]
    path = path_es if lang == "es" else path_en
    up = "../" * path.count("/") or "./"
    root = up + L["base"]
    def nav_item(k, s, t):
        a = f'<a href="{root}{s}"{" aria-current=page" if k == nav_idx else ""}>{t}</a>'
        if s not in ("videos/",):
            return a
        lbl = "Nuestras plataformas" if lang == "es" else "Our platforms"
        links = "".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in PLATFORMS)
        return (f'<div class="navdd">{a}<button type="button" class="dd-btn" aria-expanded="false" aria-label="{lbl}">▾</button>'
                f'<div class="dd-menu" role="menu"><p class="dd-h">{lbl}</p>{links}</div></div>')
    nav = "".join(nav_item(k, s, t) for k, (s, t) in enumerate(L["nav"]))
    other_href = up + (path_en if lang == "es" else path_es)
    other_lang = "en" if lang == "es" else "es"
    fnav = "".join(f'<li><a href="{root}{s}">{t}</a></li>' for s, t in L["nav"])
    body = body.replace("{up}", up).replace("{root}", root)
    page = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{up}assets/img/favicon.png">{chr(10)+'<meta name="robots" content="noindex">' if noindex else ""}
<link rel="canonical" href="https://newfire.mx/{path}">
<link rel="alternate" hreflang="es" href="https://newfire.mx/{path_es}">
<link rel="alternate" hreflang="en" href="https://newfire.mx/{path_en}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;1,400&family=Nunito:wght@600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/style.css?v={CSS_V}">
</head>
<body>
<a class="skip" href="#main">{L['skip']}</a>
<header class="site-header"><div class="wrap bar">
<a class="brand" href="{root}" aria-label="NewFire"><img src="{up}assets/img/logo.png" alt="NewFire"></a>
<a class="lang-switch" href="{other_href}" hreflang="{other_lang}" lang="{other_lang}" aria-label="{L['other_label']}"><span aria-hidden="true">🌐</span> {L['other']}</a>
<nav class="nav" aria-label="{L['nav_h']}">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap fgrid">
<div><div class="logo-box"><img src="{up}assets/img/logo-full.png" alt="NewFire"></div><p>{L['footer_tag']}</p></div>
<div><h2 class="fh">{L['nav_h']}</h2><ul>{fnav}</ul></div>
<div><h2 class="fh">{L['contact_h']}</h2><ul><li>{L['country']}</li><li><a href="mailto:info@newfire.mx">info@newfire.mx</a></li></ul></div>
</div><div class="copy">{L['rights']} · <a href="{root}{'privacidad/' if lang == 'es' else 'privacy/'}">{'Aviso de privacidad' if lang == 'es' else 'Privacy notice'}</a></div></footer>
<script src="{up}assets/site.js?v={JS_V}"></script>
<script>function loadScript(a){{var b=document.getElementsByTagName("head")[0],c=document.createElement("script");c.type="text/javascript",c.src="https://tracker.metricool.com/resources/be.js",c.onreadystatechange=a,c.onload=a,b.appendChild(c)}}loadScript(function(){{beTracker.t({{hash:"{METRICOOL_HASH}"}})}});</script>
</body>
</html>
"""
    os.makedirs(path or ".", exist_ok=True)
    with open(os.path.join(path, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)

# ---------------- Piezas ----------------
def hero(img, eyebrow, h1, p, extra="", page=True):
    return f'<section class="hero{" page" if page else ""}" style="background-image:url({{up}}assets/img/{img})"><div class="wrap"><div class="hero-inner"><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1><p>{p}</p>{extra}</div></div></section>'

def verse(q, ref, light=False):
    return f'<section class="verse {"light" if light else "band on-dark"}"><div class="wrap"><blockquote>{q}<cite>{ref}</cite></blockquote></div></section>'

def player(vid, title, lang, big=False):
    es = lang == "es"
    play = "Reproducir video" if es else "Play video"
    yt = "Abrir en YouTube" if es else "Open on YouTube"
    return (f'<figure class="vcard{" big" if big else ""}"><figcaption>{e(title)}</figcaption>'
            f'<div class="video" data-id="{vid}" data-title="{e(title)}">'
            f'<button type="button" style="background-image:url(https://i.ytimg.com/vi/{vid}/hqdefault.jpg)">'
            f'<span class="play"><span aria-hidden="true">▶</span> {play}</span></button></div>'
            f'<a class="yt" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">{yt} ↗</a></figure>')

def short_player(vid, title, lang):
    es = lang == "es"
    yt = "Ver en YouTube" if es else "Watch on YouTube"
    return (f'<figure class="vcard sh-card"><figcaption>{e(title)}</figcaption>'
            f'<div class="video short" data-id="{vid}" data-title="{e(title)}">'
            f'<button type="button" style="background-image:url(https://i.ytimg.com/vi/{vid}/hqdefault.jpg)">'
            f'<span class="play"><span aria-hidden="true">▶</span></span></button></div>'
            f'<a class="yt" href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">{yt} ↗</a></figure>')

def story_shorts(r):
    return [(v, f'{ep["t"]} · {t}') for ep in r.get("story", {}).get("eps", []) for v, t in ep.get("shorts", [])]

def in_cat(r, k): return r["cat"] == k or k in r.get("also", ())

def res_path(r, lang):
    return ("recursos/" + r["slug"][0] + "/") if lang == "es" else ("en/resources/" + r["slug"][1] + "/")

def res_card(r, lang, k=None):
    es = lang == "es"
    st = status(r, lang)
    if st == "story" and k == "series" and story_shorts(r):
        n = len(story_shorts(r))
        href = "{root}" + ("recursos/" if es else "resources/") + r["slug"][i(lang)] + "/#videos"
        return (f'<a class="card res" href="{href}"><span class="badge-s st-video">▶ {n} videos</span>'
                f'<h3>{r["t"][i(lang)]}</h3><p class="card-sub">{e(r["story"]["sub"])}</p>'
                f'<p>Serie en video: un mensajero de Dios visita a una persona que cree que nadie la ve. Episodio 1: La mujer del tianguis, en partes cortas.</p>'
                f'<span class="btn btn-flame">Ver los {n} videos →</span></a>')
    n = len(r["videos"][lang])
    label = {"video": (f"Ver {'el video' if n == 1 else f'los {n} videos'}" if es else f"Watch {'the video' if n == 1 else f'the {n} videos'}"),
             "ask": "Pedir este estudio" if es else "Request this study",
             "files": "Leer el estudio" if es else "Read the study",
             "story": "Leer la historia" if es else "Read the story",
             "reflection": "Escuchar" if es else "Listen",
             "soon": "Ver detalles" if es else "See details",
             "book": "Ver el libro" if es else "See the book"}[st]
    badge = {"video": (f"▶ {n} video{'s' if n > 1 else ''}"),
             "ask": "✉ " + ("Por correo" if es else "By email"),
             "files": "📖 " + ("Para leer aquí o imprimir" if es else "Read here or print"),
             "story": "📖 " + ("Para leer aquí o imprimir" if es else "Read here or print"),
             "reflection": "🎧 " + ("Para escuchar · 5 min" if es else "To listen · 5 min"),
             "soon": "Próximamente" if es else "Coming soon",
             "book": "★ " + ("Ya a la venta" if es else "Now available")}[st]
    href = "{root}" + ("recursos/" if es else "resources/") + r["slug"][i(lang)] + "/"
    sub = f'<p class="card-sub">{e(r["story"]["sub"])}</p>' if r.get("story") else ""
    return (f'<a class="card res" href="{href}"><span class="badge-s st-{st}">{badge}</span>'
            f'<h3>{r["t"][i(lang)]}</h3>{sub}<p>{r["d"][i(lang)]}</p><span class="btn btn-flame">{label} →</span></a>')


# ---------------- Estudios escritos (texto completo en la página) ----------------
# El texto de cada estudio vive en datos/estudios/<nombre>.json (el mismo que genera el Word y el PDF).
import re
def md(s): return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))
def study_html(name, lang):
    path = os.path.join("datos", "estudios", name + ".json")
    if not os.path.exists(path): return ""
    d = json.load(open(path, encoding="utf-8"))
    out = f'<p class="st-version">{e(d["version"])}</p>'
    for b in d["blocks"]:
        k = b[0]
        if k == "h":
            if b[1].startswith(("Para ir más lejos", "Go deeper")): break
            out += f'<h2 class="st-h">{e(b[1])}</h2>'
        elif k == "h2": out += f'<h3 class="st-h2">{md(b[1])}</h3>'
        elif k == "p": out += f'<p>{md(b[1])}</p>'
        elif k == "v": out += f'<blockquote class="st-verse">“{e(b[1])}”<cite>{e(b[2])}</cite></blockquote>'
        elif k == "list": out += '<ul class="st-list">' + "".join(f'<li>{md(x)}</li>' for x in b[1]) + "</ul>"
        elif k == "prayer": out += f'<div class="st-prayer"><p>{md(b[1])}</p></div>'
    return f'<article class="study">{out}</article>'

# ---------------- Historias para leer (texto completo en la página) ----------------
# El texto vive en datos/historias/<data>.json: lista de capítulos {n, t, ps}. Es el mismo texto del PDF.
def story_page(r, lang, back):
    S = r["story"]
    out = f'<section class="detail story-page"><div class="wrap narrow">{back}'
    out += (f'<header class="story-head"><p class="eyebrow">Historias para leer</p><h1 class="story-title">{e(r["t"][0]).upper()}</h1>'
            f'<p class="story-sub">{e(S["sub"])}</p><p class="intro">{e(r["d"][0])}</p></header>')
    for ep in S["eps"]:
        ch = json.load(open(os.path.join("datos", "historias", ep["data"] + ".json"), encoding="utf-8"))
        f = "{up}assets/historias/" + ep["file"]
        dl = (f'<div class="dl-row">{big_btn(f + ".pdf", "📄 Abrir en PDF")}'
              f'{big_btn(f + ".docx", "📝 Descargar en Word", "outline")}</div>')
        out += (f'<div class="ep-card"><img class="ep-cover" src="{{up}}assets/historias/{ep["cover"]}" alt="Portada del episodio {ep["n"]}: {e(ep["t"])}" loading="lazy">'
                f'<div class="ep-info"><p class="ep-n">Episodio {ep["n"]}</p><h2 class="ep-t">{e(ep["t"])}</h2>'
                f'<p>Puedes leer la historia completa aquí abajo. Si prefieres imprimirla o guardarla, tócala aquí:</p>{dl}</div></div>')
        if ep.get("shorts"):
            sh = ep["shorts"]; falta = ep.get("parts", len(sh)) - len(sh)
            out += (f'<section class="story-videos" id="videos"><h2>📱 Mírala en video</h2>'
                    f'<p>Esta historia también está en video, en {ep.get("parts", len(sh))} partes cortas. Toca una parte para verla aquí mismo. Empieza por la Parte 1.</p>'
                    + (f'<p class="hint">Ya están las partes 1 a {len(sh)}. Pronto subiremos las demás.</p>' if falta > 0 else "")
                    + f'<div class="shorts">{"".join(short_player(v, t, lang) for v, t in sh)}</div></section>')
        toc = "".join(f'<li><a href="#ep{ep["n"]}-{c["n"].lower()}">{c["n"]}. {e(c["t"])}</a></li>' for c in ch)
        out += f'<nav class="story-toc" aria-label="Capítulos"><h2>Capítulos</h2><ol>{toc}</ol></nav>'
        body = f'<blockquote class="st-verse story-epi">“{e(ep["verse"][0])}”<cite>{e(ep["verse"][1])}</cite></blockquote>'
        for c in ch:
            body += f'<h2 class="story-ch" id="ep{ep["n"]}-{c["n"].lower()}"><span>{c["n"]}.</span> {e(c["t"])}</h2><p class="orn" aria-hidden="true">❦</p>'
            body += "".join(f'<p>{e(p)}</p>' for p in c["ps"])
        body += '<p class="story-end">FIN</p>'
        out += f'<article class="study story">{body}</article>'
        out += (f'<div class="notice small"><p>¿Quieres imprimir esta historia o compartirla?</p>{dl}'
                f'<p class="dl-help">PDF se abre en casi cualquier teléfono o computadora. Word sirve si tienes Microsoft Word.</p></div>')
    return out + f'<p class="more-row">{back}</p></div></section>'

# ---------------- Reflexiones: Salmos y Proverbios (audio de 5 minutos + texto) ----------------
# Texto en datos/reflexiones/<data>.json (el mismo guion del Word, sin las pausas). Audio mp3 en assets/reflexiones/.
def reflection_body(r, lang):
    es = lang == "es"
    data, mp3 = r["reflection"][lang]
    d = json.load(open(os.path.join("datos", "reflexiones", data + ".json"), encoding="utf-8"))
    out = (f'<div class="refl-audio"><p class="refl-h">🎧 {"Escúchala aquí" if es else "Listen here"}</p>'
           f'<p>{"Toca el botón ▶ para oírla. Dura unos 5 minutos." if es else "Tap the ▶ button to hear it. It lasts about 5 minutes."}</p>'
           f'<audio controls preload="metadata" src="{{up}}assets/reflexiones/{mp3}"></audio></div>')
    out += (f'<div class="refl-phrase"><p class="eyebrow">{"Para llevar hoy contigo" if es else "To carry with you today"}</p>'
            f'<p class="refl-q">“{e(d["phrase"])}”</p><cite>{e(d["ref"])}</cite></div>')
    out += f'<h2 class="st-h">{"Si prefieres leerla" if es else "If you would rather read it"}</h2>'
    out += f'<p class="st-version">{e(d["version"])}</p>'
    out += '<article class="study refl-text">' + "".join(f'<p>{e(p)}</p>' for p in d["ps"]) + '</article>'
    return out

# ---------------- Estudio largo por partes: Las costumbres del pueblo de Dios ----------------
# El texto vive en datos/estudios/costumbres-del-pueblo-de-dios.json (el mismo que genera el Word y el PDF).
# Página principal del estudio + una página por cada parte (parte-1/ ... parte-4/). Solo en español.
TAG_TXT = {"BUENA": "✔ Buena", "MALA": "✖ Mala", "MIXTA": "● Mixta"}
def cos_blocks(blocks, tables):
    out = ""
    for b in blocks:
        k = b[0]
        if k == "p": out += f'<p>{md(b[1])}</p>'
        elif k == "li": out += f'<ul class="st-list"><li>{md(b[1])}</li></ul>'
        elif k == "v": out += f'<blockquote class="st-verse">«{e(b[1])}»<cite>{e(b[2].replace(", RV1909", ""))}</cite></blockquote>'
        elif k == "h": out += f'<h2 class="st-h">{e(b[1])}</h2>'
        elif k == "h2": out += f'<h3 class="st-h2">{e(b[1])}</h3>'
        elif k == "table":
            rows = tables[b[1]]
            out += ('<div class="st-table-wrap"><table class="st-table"><thead><tr>' + "".join(f'<th>{e(c)}</th>' for c in rows[0]) + '</tr></thead><tbody>'
                    + "".join('<tr>' + "".join(f'<td>{e(c)}</td>' for c in row) + '</tr>' for row in rows[1:]) + '</tbody></table></div>')
    return out.replace('</ul><ul class="st-list">', "")

def cos_dl(f, what):
    return (f'<div class="dl-row">{big_btn(f + ".pdf", "📄 Abrir en PDF")}{big_btn(f + ".docx", "📝 Descargar en Word", "outline")}</div>'
            f'<p class="dl-help">{what} PDF se abre en casi cualquier teléfono o computadora. Word sirve si tienes Microsoft Word.</p>')

def costumbres_pages(r, back):
    D = json.load(open(os.path.join("datos", "estudios", r["files"]["es"] + ".json"), encoding="utf-8"))
    base = res_path(r, "es"); f = "{up}assets/estudios/" + r["files"]["es"]
    parts = D["parts"]
    def legend():
        return ('<div class="cos-legend">' + "".join(f'<span class="tag tag-{k.lower()}">{v}</span>' for k, v in TAG_TXT.items()) + '</div>')
    def part_cards(cur=None):
        out = '<div class="cos-parts">'
        for k, pt in enumerate(parts, 1):
            n = sum(len(s["items"]) for s in pt["sections"])
            first = pt["sections"][0]["items"][0]["n"]; last = pt["sections"][-1]["items"][-1]["n"]
            name = pt["title"].split(". ", 1)[1]
            here = ' aria-current="page"' if k == cur else ""
            out += (f'<a class="cos-part{" here" if k == cur else ""}" href="{{root}}{base}parte-{k}/"{here}><span class="cos-pn">Parte {k}</span>'
                    f'<span class="cos-pt">{e(name)}</span><span class="cos-pc">Costumbres {first} a {last} ({n})</span>'
                    f'<span class="btn btn-flame">{"Estás aquí" if k == cur else "Leer la parte " + str(k) + " →"}</span></a>')
        return out + '</div>'
    # ---- Página principal ----
    body = f'<section class="detail"><div class="wrap narrow">{back}<p class="eyebrow">Estudios bíblicos</p><h1>{e(r["t"][0])}</h1><p class="intro">{e(r["d"][0])}</p>'
    body += ('<div class="notice"><p>Es un estudio largo, por eso lo dividimos en <strong>4 partes</strong>. Toca la parte que quieras leer. Puedes empezar por la que más te interese.</p></div>')
    body += part_cards()
    body += f'<article class="study"><h2 class="st-h">Cómo leer este estudio</h2>{legend()}{cos_blocks(D["intro"], D["tables"])}</article>'
    body += study_promo("es")
    body += f'<article class="study">{cos_blocks(D["conclusion"], D["tables"])}</article>'
    sv = r["study_video"]["es"]
    body += '<h2 class="st-h">Sigue aprendiendo: mira nuestro estudio en video</h2>' + player(sv[0], sv[1], "es", big=True)
    body += f'<div class="notice small"><p>¿Quieres imprimir o guardar el estudio completo (las 4 partes juntas)?</p>{cos_dl(f, "Es un documento largo, de unas 100 páginas.")}</div>'
    body += f'<p class="more-row">{back}</p></div></section>'
    write("es", base, "en/resources/", 1, f'{r["t"][0]} – NewFire', r["d"][0], body)
    # ---- Cada parte ----
    sback = f'<a class="back" href="{{root}}{base}">← Volver al estudio</a>'
    for k, pt in enumerate(parts, 1):
        name = pt["title"].split(". ", 1)[1]
        fp = f + f"-parte-{k}"
        b = f'<section class="detail"><div class="wrap narrow">{sback}<p class="eyebrow">{e(r["t"][0])} · Parte {k} de {len(parts)}</p><h1>{e(name)}</h1>'
        b += f'<div class="notice small"><p>Puedes leer esta parte completa aquí abajo. Si prefieres imprimirla o guardarla, tócala aquí:</p>{cos_dl(fp, "")}</div>'
        b += f'<article class="study">{cos_blocks(pt["intro"], D["tables"])}{legend()}</article>'
        toc = "".join(f'<li><a href="#tema-{j}">{e(s["title"])}</a></li>' for j, s in enumerate(pt["sections"], 1))
        b += f'<nav class="story-toc" aria-label="Temas de esta parte"><h2>Temas de esta parte</h2><ol>{toc}</ol></nav>'
        b += '<article class="study">'
        for j, s in enumerate(pt["sections"], 1):
            b += f'<h2 class="st-h" id="tema-{j}">{e(s["title"])}</h2>'
            for it in s["items"]:
                b += (f'<section class="cos-item" id="costumbre-{it["n"]}"><h3 class="st-h2"><span class="cos-n">{it["n"]}.</span> {e(it["t"])} '
                      f'<span class="tag tag-{it["tag"].lower()}">{TAG_TXT[it["tag"]]}</span></h3>{cos_blocks(it["blocks"], D["tables"])}</section>')
        b += '</article>'
        nxt = (big_btn(f'{{root}}{base}parte-{k + 1}/', f"Seguir con la parte {k + 1} →") if k < len(parts)
               else big_btn(f'{{root}}{base}', "Leer la conclusión del estudio →"))
        b += f'<div class="notice"><p>Terminaste la parte {k}.</p><div class="dl-row">{nxt}</div></div>'
        b += '<h2 class="st-h">Las 4 partes del estudio</h2>' + part_cards(k)
        b += f'<div class="notice small"><p>¿Quieres imprimir esta parte o compartirla?</p>{cos_dl(fp, "")}</div>'
        b += f'<p class="more-row">{sback}</p></div></section>'
        write("es", f"{base}parte-{k}/", "en/resources/", 1, f'Parte {k}: {name} – {r["t"][0]} – NewFire',
              f'{r["t"][0]}, parte {k}: {name}. Costumbres buenas, malas y mixtas en la Biblia.', b)

def big_btn(href, text, kind="flame"):
    return f'<a class="btn btn-{kind}" href="{href}">{text}</a>'

# ---------------- Páginas ----------------
for lang in ("es", "en"):
    es = lang == "es"
    R = "{root}"
    L = T[lang]
    res_s, nov_s, vid_s, pod_s, about_s, contact_s = [s for s, _ in L["nav"][1:]]
    ready = [r for r in RES if status(r, lang) not in ("soon", "hidden")]
    soon = [r for r in RES if status(r, lang) == "soon"]

    # ---------- Inicio / Home ----------
    tiles = [
     ("▶", "Ver videos" if es else "Watch videos", "Enseñanzas bíblicas en video." if es else "Bible teachings on video.", R + vid_s),
     ("📖", "Estudiar la Biblia" if es else "Study the Bible", "Estudios libro por libro." if es else "Studies book by book.", R + res_s + "#" + ("estudios" if es else "studies")),
     ("🙏", "Orar" if es else "Pray", "Oraciones y meditaciones." if es else "Prayers and meditations.", R + res_s + "#" + ("oracion" if es else "prayer")),
     ("✉", "Escribirnos" if es else "Write to us", "Pide oración o un estudio." if es else "Ask for prayer or a study.", R + contact_s),
    ]
    tiles_html = "".join(f'<a class="tile" href="{h}"><span class="ti" aria-hidden="true">{ic}</span><span class="tt">{t}</span><span class="td">{d}</span></a>' for ic, t, d, h in tiles)
    feat = [r for r in RES if status(r, lang) == "video"][:3]
    latest = [v for r in RES for v in r["videos"][lang]][:2]
    home = hero("hero-home.jpg",
        "Bienvenidos a NewFire México" if es else "Welcome to NewFire",
        ("Encendiendo Corazones <em>para Cristo</em>" if es else "Setting Hearts on Fire <em>for Christ</em>"),
        ("Estudios bíblicos, videos y oraciones gratis, en español e inglés." if es else "Free Bible studies, videos, and prayers in English and Spanish."),
        f'<div class="actions">{big_btn(R + vid_s, ("▶ Ver los videos" if es else "▶ Watch the videos"))}{big_btn(R + res_s, ("Ver los recursos" if es else "See the resources"), "light")}</div>', page=False) + feature_strip(lang) + nexus_block(lang)
    home += f'''<section class="tiles-sec"><div class="wrap"><h2 class="center">{"¿Qué quieres hacer hoy?" if es else "What would you like to do today?"}</h2>
<div class="tiles">{tiles_html}</div></div></section>''' + pins_block(lang)
    home += verse("“Porque yo sé los pensamientos que tengo acerca de vosotros, dice Jehová, pensamientos de paz, y no de mal, para daros el fin que esperáis.”" if es else
                  "“For I know the plans I have for you,” declares the Lord, “plans to prosper you and not to harm you, plans to give you hope and a future.”",
                  "Jeremías 29:11" if es else "Jeremiah 29:11")
    home += f'''<section class="alt"><div class="wrap"><h2 class="center">{"Recursos destacados" if es else "Featured resources"}</h2>
<p class="lead center">{"Toca uno para ver sus videos." if es else "Tap one to watch its videos."}</p>
<div class="grid-3">{"".join(res_card(r, lang) for r in feat)}</div>
<p class="center more-row">{big_btn(R + res_s, ("Ver todos los recursos →" if es else "See all resources →"), "outline")}</p></div></section>
<section><div class="wrap"><h2 class="center">{"Videos recientes" if es else "Latest videos"}</h2>
<div class="vgrid two">{"".join(player(v, t, lang) for v, t in latest)}</div>
<p class="center more-row">{big_btn(R + vid_s, ("Ver todos los videos →" if es else "See all videos →"), "outline")}</p></div></section>
<section class="band on-dark"><div class="wrap split">
<div class="photo"><img src="{{up}}assets/img/mission.jpg" alt="" loading="lazy"></div>
<div><p class="eyebrow">{"Nuestra misión" if es else "Our mission"}</p><h2>{"Un fuego nuevo para las Américas" if es else "A new fire for the Americas"}</h2>
<p>{"Llevar recursos cristianos de calidad a cada hogar, iglesia y corazón en Estados Unidos, México y Sudamérica. Todo lo que encuentras aquí ha sido preparado con oración y amor, para que crezcas en tu fe y la compartas." if es else "To bring quality Christian resources to every home, church, and heart across the United States, Mexico, and South America. Everything here has been prepared with prayer and love, so you can grow in your faith and share it."}</p>
<p class="more-row">{big_btn(R + about_s, ("Conoce más de nosotros" if es else "Learn more about us"), "gold")}</p></div>
</div></section>'''
    write(lang, "", "en/", 0, "NewFire México – Recursos cristianos" if es else "NewFire – Free Christian Resources",
          "Estudios bíblicos, videos y oraciones gratis en español e inglés." if es else "Free Bible studies, videos, and prayers in English and Spanish.", home)

    # ---------- Recursos / Resources ----------
    jump = "".join(f'<a class="jump" href="#{a[i(lang)]}"><span aria-hidden="true">{ic}</span> {n[i(lang)]}</a>'
                   for k, n, a, ic in CATS if any(in_cat(r, k) for r in ready))
    secs = ""
    for k, n, a, ic in CATS:
        items = [r for r in ready if in_cat(r, k)]
        if not items: continue
        secs += f'<section class="res-sec" id="{a[i(lang)]}"><div class="wrap"><h2><span aria-hidden="true">{ic}</span> {n[i(lang)]}</h2><div class="grid-3">{"".join(res_card(r, lang, k) for r in items)}</div></div></section>'
    if soon:
        secs += f'''<section class="res-sec alt" id="{"proximamente" if es else "coming-soon"}"><div class="wrap"><h2>{"Próximamente" if es else "Coming soon"}</h2>
<p class="lead">{"Estamos preparando estos recursos para la página." if es else "We are getting these resources ready for the site."}</p>
<ul class="soon">{"".join(f'<li><a href="{R}{res_s}{r["slug"][i(lang)]}/">{r["t"][i(lang)]}</a></li>' for r in soon)}</ul></div></section>'''
    resp = hero("hero-resources.jpg", "Biblioteca" if es else "Library", "Recursos gratuitos" if es else "Free Resources",
                "Toca un recurso para abrirlo. Cada uno tiene su propia página con sus videos." if es else "Tap a resource to open it. Each one has its own page with its videos.")
    resp += f'<nav class="jumps wrap" aria-label="{"Secciones" if es else "Sections"}">{jump}</nav>' + secs.replace('<section class="res-sec" id="series">', nexus_block(lang) + '<section class="res-sec" id="series">', 1)  # NEXUS justo antes de Series en video
    write(lang, "recursos/", "en/resources/", 1, "Recursos – NewFire" if es else "Resources – NewFire",
          "Recursos cristianos gratuitos." if es else "Free Christian resources.", resp)

    # ---------- Novelas ----------
    B = BOOK[lang]
    book_url = R + ("recursos/el-forastero-en-casa-de-zacarias/" if es else "resources/the-stranger-in-zechariahs-house/")
    voz_r = next(r for r in RES if r["slug"][0] == "la-voz-que-estremece-los-huesos")
    novp = hero("hero-resources.jpg", "Novelas de NewFire" if es else "NewFire Novels", "Novelas" if es else "Novels",
                "Historias que caminan detrás de la Biblia, sin cambiarle nada." if es else "Stories that walk behind the Bible, without changing anything.")
    novp += f'''<section class="novels"><div class="wrap">
<p class="lead center">{"En nuestras novelas se inventa con una sola regla: solo en los silencios de la Biblia, y nunca contra lo que la Biblia dice." if es else "In our novels things are imagined by one rule: only in the silences of the Bible, and never against what the Bible says."}</p>
<article class="novel"><a class="novel-cover" href="{book_url}"><img src="{{up}}assets/forastero/{B["cover"]}" alt="{"Portada de" if es else "Cover of"} {e(B["title"])}" width="600" height="900"></a>
<div><p class="eyebrow">★ {"Ya a la venta en Amazon" if es else "Now on Amazon"}</p><h2>{B["title"]}</h2><p class="card-sub">{B["sub"]}</p>
<p>{B["desc"][1]}</p>
<div class="actions"><a class="btn btn-flame" href="{book_url}">{"Conocer la novela →" if es else "About the novel →"}</a><a class="btn btn-outline" href="{B["main"]}" target="_blank" rel="noopener">🛒 {"Comprar en Amazon" if es else "Buy on Amazon"}</a><a class="btn btn-gold" href="{R}{"capitulo-gratis/" if es else "free-chapter/"}">📖 {"Lee gratis el 1er capítulo" if es else "Read chapter 1 free"}</a></div></div></article>
<h2 class="center soon-h">{"Próximamente" if es else "Coming soon"}</h2>
<article class="novel soon-novel"><div><h3>{voz_r["t"][i(lang)]}</h3><p>{"Una trilogía que narra el recorrido de la Palabra de Dios a través de los siglos." if es else "A trilogy that tells the journey of the Word of God through the centuries."} {voz_r["d"][i(lang)].split(". ", 1)[1]}</p>
<a class="btn btn-outline" href="{R}{res_path(voz_r, lang).split("/", 1)[1] if not es else res_path(voz_r, lang)}">{"Ver detalles" if es else "See details"}</a></div></article>
</div></section>'''
    novp += verse("«Amaréis pues al extranjero: porque extranjeros fuisteis vosotros en tierra de Egipto.»" if es else "“Love ye therefore the stranger: for ye were strangers in the land of Egypt.”", "Deuteronomio 10:19" if es else "Deuteronomy 10:19")
    write(lang, "novelas/", "en/novels/", 2, "Novelas – NewFire" if es else "Novels – NewFire",
          "Novelas cristianas de NewFire, fieles a las Escrituras." if es else "Christian novels from NewFire, faithful to the Scriptures.", novp)

    # ---------- Capítulo gratis ----------
    write(lang, "capitulo-gratis/", "en/free-chapter/", 2,
          ("Lee gratis el primer capítulo – El Forastero en Casa de Zacarías" if es else "Read the first chapter free – The Stranger in Zechariah’s House"),
          ("Recibe gratis por correo el primer capítulo de la novela «El Forastero en Casa de Zacarías»." if es else "Get the first chapter of the novel “The Stranger in Zechariah’s House” free by email."),
          chapter_form(lang, big=True)
          + f'''<section class="about-book"><div class="wrap narrow center"><p class="lead">{BOOK[lang]["desc"][1]}</p>
<div class="actions" style="justify-content:center"><a class="btn btn-outline" href="{book_url}">{"Conocer la novela →" if es else "About the novel →"}</a></div></div></section>'''
          + verse("«Peregrino soy en tierra ajena.»" if es else "“I have been a stranger in a strange land.”", "Éxodo 2:22" if es else "Exodus 2:22"))

    # ---------- Capítulo 1 para leer en línea (lo abre el correo de bienvenida) ----------
    C1 = json.load(open(f"content/forastero-cap1-{lang}.json", encoding="utf-8"))
    pdf = "el-forastero-capitulo-1.pdf" if es else "the-stranger-chapter-1.pdf"
    write(lang, "capitulo-1/", "en/chapter-1/", 2,
          ("Capítulo 1 – El Forastero en Casa de Zacarías" if es else "Chapter 1 – The Stranger in Zechariah’s House"),
          ("Primer capítulo de la novela «El Forastero en Casa de Zacarías», de Carlos Rulo." if es else "First chapter of the novel “The Stranger in Zechariah’s House”, by Carlos Rulo."),
          f'''<article class="reader"><div class="wrap narrow">
<p class="eyebrow center">{"Primer capítulo · Muestra gratuita" if es else "First chapter · Free sample"}</p>
<h1 class="center">{BOOK[lang]["title"]}</h1><p class="card-sub center">{BOOK[lang]["sub"]} · Carlos Rulo</p>
<p class="center reader-dl"><a class="btn btn-outline" href="{{up}}assets/forastero/{pdf}" download>⬇ {"Descargar en PDF" if es else "Download as PDF"}</a></p>
<hr><p class="eyebrow center">{"Primera parte · El extranjero" if es else "Part One · The Stranger"}<br>{"Capítulo 1" if es else "Chapter 1"}</p>
<h2 class="center">{C1["title"]}</h2><p class="card-sub center">{C1["sub"]}</p>
<div class="reader-body">{C1["body"]}</div>
<hr><h3 class="center reader-note-h">{"Nota del autor" if es else "Author’s note"}</h3><div class="reader-note">{C1["note"]}</div>
</div></article>
<section class="band on-dark"><div class="wrap narrow center"><h2>{"La historia continúa" if es else "The story continues"}</h2>
<p class="lead">{"Franco está por abrir los ojos muy lejos de su cuarto. Sigue leyendo en el libro completo, disponible en Amazon en tapa blanda, tapa dura y Kindle." if es else "Frank is about to open his eyes very far from his room. Keep reading in the full book, available on Amazon in paperback, hardcover and Kindle."}</p>
<div class="actions" style="justify-content:center"><a class="btn btn-gold" href="{B["main"]}" target="_blank" rel="noopener">🛒 {"Consíguelo en Amazon" if es else "Get it on Amazon"}</a><a class="btn btn-light" href="{book_url}">{"Más sobre la novela" if es else "More about the novel"}</a></div>
<p class="reader-legal">{"© 2026 Carlos Rulo. Todos los derechos reservados. Esta muestra puede compartirse libremente, completa y sin cambios. Las citas bíblicas siguen la Reina-Valera 1909." if es else "© 2026 Carlos Rulo. All rights reserved. This sample may be shared freely, complete and unchanged. Scripture quotations follow the King James Version."}</p></div></section>''', noindex=True)

    # ---------- Aviso de privacidad ----------
    pt, pd, psec = PRIVACY[lang]
    pbody = "".join(f"<h2>{h}</h2>" + ("".join(f"<p>{x}</p>" for x in xs) if len(xs) == 1 else "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>") for h, xs in psec)
    write(lang, "privacidad/", "en/privacy/", -1, f"{pt} – NewFire", pd,
          f'<section class="about-book legal"><div class="wrap narrow"><h1>{pt}</h1><p class="lead">{pd}</p>{pbody}</div></section>')

    # ---------- Página de cada recurso ----------
    back = f'<a class="back" href="{R}{res_s}">← {"Todos los recursos" if es else "All resources"}</a>'
    for r in RES:
        st = status(r, lang)
        if st == "hidden": continue
        if r.get("costumbres"):
            costumbres_pages(r, back)
            continue
        if st == "story":
            write(lang, res_path(r, "es"), "en/resources/", 1, f'{r["t"][i(lang)]} – {r["story"]["sub"]} – NewFire', r["d"][i(lang)],
                  story_page(r, lang, back))
            continue
        cat = next(c for c in CATS if c[0] == r["cat"])
        vids = r["videos"][lang]
        body = f'<section class="detail"><div class="wrap narrow">{back}<p class="eyebrow">{cat[1][i(lang)]}</p><h1>{r["t"][i(lang)]}</h1><p class="intro">{r["d"][i(lang)]}</p>'
        if st == "book":
            nback = f'<a class="back" href="{R}{nov_s}">← {"Todas las novelas" if es else "All novels"}</a>'
            write(lang, res_path(r, "es"), res_path(r, "en"), 2, f'{r["t"][i(lang)]} – NewFire', r["d"][i(lang)],
                  f'<div class="wrap" style="padding-top:28px">{nback}</div>' + book_block(lang, full=True) + chapter_form(lang) + book_about(lang))
            continue
        if st == "video":
            if len(vids) > 1:
                body += f'<p class="hint">{"Este recurso tiene" if es else "This resource has"} {len(vids)} videos. {"Toca el que quieras ver." if es else "Tap the one you want to watch."}</p>'
            body += "".join(player(v, t, lang, big=True) for v, t in vids)
        elif st == "files":
            f = "{up}assets/estudios/" + r["files"][lang]
            dl = (f'<div class="dl-row">{big_btn(f + ".pdf", ("📄 Abrir en PDF" if es else "📄 Open as PDF"))}'
                  f'{big_btn(f + ".docx", ("📝 Descargar en Word" if es else "📝 Download in Word"), "outline")}</div>')
            body += (f'<div class="notice small"><p>{"Puedes leer el estudio completo aquí abajo. Si prefieres imprimirlo o guardarlo, tócalo aquí:" if es else "You can read the whole study right here below. If you would rather print it or save it, tap here:"}</p>{dl}</div>')
            body += study_promo(lang)
            body += study_html(r["files"][lang], lang)
            sv = r.get("study_video", {}).get(lang)
            if sv:
                body += f'<h2 class="st-h">{"Sigue aprendiendo: mira nuestro estudio en video" if es else "Keep learning: watch our video study"}</h2>' + player(sv[0], sv[1], lang, big=True)
            body += (f'<div class="notice small"><p>{"¿Quieres imprimir este estudio o compartirlo?" if es else "Would you like to print this study or share it?"}</p>{dl}'
                     f'<p class="dl-help">{"PDF se abre en casi cualquier teléfono o computadora. Word sirve si tienes Microsoft Word." if es else "PDF opens on almost any phone or computer. Word is for those who have Microsoft Word."}</p></div>')
        elif st == "reflection":
            body += reflection_body(r, lang)
        elif st == "ask":
            body += (f'<div class="notice"><p>{"Este es un estudio escrito. Escríbenos y con gusto te lo enviamos por correo, sin costo." if es else "This is a written study. Write to us and we will gladly send it to you by email, free of charge."}</p>'
                     f'{big_btn(R + contact_s + "?asunto=resources", ("✉ Pedir este estudio" if es else "✉ Request this study"))}</div>')
        else:
            body += (f'<div class="notice"><p>{"Estamos preparando este recurso para la página. Muy pronto lo verás aquí." if es else "We are getting this resource ready for the site. You will see it here very soon."}</p>'
                     f'{big_btn(R + vid_s, ("▶ Mientras tanto, ver otros videos" if es else "▶ Meanwhile, watch other videos"))}</div>')
        body += f'<p class="more-row">{back}</p></div></section>'
        write(lang, res_path(r, "es"), res_path(r, "en"), 1, f'{r["t"][i(lang)]} – NewFire', r["d"][i(lang)], body)

    # ---------- Videos ----------
    vid = hero("hero-home.jpg", "NewFire TV", "Videos",
               "Toca un video para verlo aquí mismo. Están ordenados por tema." if es else "Tap a video to watch it right here. They are grouped by topic.")
    groups = ""
    for r in RES:
        vs = r["videos"][lang]
        if r.get("story") and status(r, lang) == "story" and story_shorts(r):
            groups += (f'<section class="vgroup"><div class="wrap"><div class="vhead"><h2>{r["t"][i(lang)]} · {e(r["story"]["sub"])}</h2>'
                       f'<a class="more" href="{R}{res_s}{r["slug"][i(lang)]}/">Leer la historia →</a></div>'
                       f'<div class="shorts">{"".join(short_player(v, t, lang) for v, t in story_shorts(r))}</div></div></section>')
        if not vs: continue
        groups += (f'<section class="vgroup"><div class="wrap"><div class="vhead"><h2>{r["t"][i(lang)]}</h2>'
                   f'<a class="more" href="{R}{res_s}{r["slug"][i(lang)]}/">{"Ver este recurso" if es else "Open this resource"} →</a></div>'
                   f'<div class="vgrid two">{"".join(player(v, t, lang) for v, t in vs)}</div></div></section>')
    if EXTRA_VIDEOS[lang]:
        groups += (f'<section class="vgroup"><div class="wrap"><div class="vhead"><h2>{"Más enseñanzas" if es else "More teachings"}</h2></div>'
                   f'<div class="vgrid two">{"".join(player(v, t, lang) for v, t in EXTRA_VIDEOS[lang])}</div></div></section>')
    write(lang, "videos/", "en/videos/", 3, "Videos – NewFire", "Videos de NewFire." if es else "NewFire videos.", vid + groups)

    # ---------- Podcast ----------
    write(lang, "podcast/", "en/podcast/", 4, f'Podcast {POD[lang]["name"]} – NewFire', POD[lang]["desc"], pod_page(lang))

    # ---------- Nosotros / About ----------
    vals = [("▲", "La Palabra de Dios" if es else "The Word of God", "Creemos que la Biblia es la Palabra inspirada de Dios, la autoridad final para la fe y la vida cristiana." if es else "We believe the Bible is the inspired Word of God, the ultimate authority for faith and Christian life."),
            ("♥", "Amor al prójimo" if es else "Love for Others", "Servimos a nuestra comunidad con amor genuino, siguiendo el ejemplo de Cristo en cada acción y recurso." if es else "We serve our community with genuine love, following the example of Christ in every action and resource."),
            ("☆", "Excelencia" if es else "Excellence", "Todo lo que hacemos, lo hacemos con excelencia, ofreciendo recursos de calidad que honren a Dios." if es else "Everything we do, we do with excellence, offering quality resources that honor God."),
            ("👥", "Comunidad" if es else "Community", "Creemos en el cuerpo de Cristo. Cada creyente tiene un lugar y un propósito en la familia de Dios." if es else "We believe in the body of Christ. Every believer has a place and a purpose in the family of God.")]
    about = hero("hero-about.jpg", "Nuestra historia" if es else "Our story", "Sobre NewFire" if es else "About NewFire",
                 "Conoce quiénes somos, de dónde venimos y hacia dónde vamos." if es else "Learn who we are, where we come from, and where we are going.")
    about += f'''<section><div class="wrap split">
<div><p class="eyebrow">{"Cómo empezamos" if es else "How we started"}</p><h2>{"Un llamado, una llama" if es else "A calling, a flame"}</h2>
<p>{"NewFire nació en 2020 de la visión de un grupo de creyentes en la Ciudad de México que soñaban con un ministerio que llegara a cada rincón del país. En un mundo donde la información abunda pero los recursos espirituales confiables escasean, sentimos que Dios nos llamaba a hacer algo diferente." if es else "NewFire was born in 2020 from the vision of a group of believers in Mexico City who dreamed of a ministry that would reach every corner of the country. In a world where information is abundant but trustworthy spiritual resources are scarce, we felt God calling us to do something different."}</p>
<p>{"Hoy compartimos estudios bíblicos, series en video, oraciones y novelas bíblicas en español e inglés, para que la Palabra llegue a más personas." if es else "Today we share Bible studies, video series, prayers, and biblical novels in Spanish and English, so the Word can reach more people."}</p></div>
<div class="photo"><img src="{{up}}assets/img/mission.jpg" alt="" loading="lazy"></div></div></section>
<section class="band on-dark center"><div class="wrap"><p class="eyebrow">{"Nuestra misión" if es else "Our mission"}</p>
<blockquote class="mission-q">{"Equipar al pueblo de Dios en Estados Unidos, México y Sudamérica con recursos que transforman vidas." if es else "To equip the people of God across the United States, Mexico, and South America with resources that transform lives."}</blockquote>
<p class="lead">{"Cada recurso que creamos tiene un solo propósito: que más personas conozcan, amen y sirvan a Jesucristo." if es else "Every resource we create has one single purpose: that more people come to know, love, and serve Jesus Christ."}</p></div></section>
<section class="alt"><div class="wrap center"><p class="eyebrow">{"Lo que nos mueve" if es else "What drives us"}</p><h2>{"Nuestros valores" if es else "Our Values"}</h2>
<div class="grid-4">{"".join(f'<div class="card value"><div class="icon" aria-hidden="true">{ic}</div><h3>{h}</h3><p>{p}</p></div>' for ic,h,p in vals)}</div></div></section>
<section class="center"><div class="wrap"><h2>{"¿Quieres ser parte?" if es else "Want to be part of it?"}</h2>
<p class="lead">{"Hay un lugar para ti en la familia NewFire." if es else "There is a place for you in the NewFire family."}</p>
<p class="more-row">{big_btn(R + contact_s, ("✉ Escríbenos" if es else "✉ Write to us"))}</p></div></section>'''
    write(lang, "nosotros/", "en/about/", 5, "Nosotros – NewFire" if es else "About – NewFire", "Quiénes somos." if es else "Who we are.", about)

    # ---------- Contacto / Contact ----------
    opts = [("resources", "Pedir un recurso o estudio" if es else "Request a resource or study"), ("prayer", "Petición de oración" if es else "Prayer request"),
            ("join", "Quiero unirme a NewFire" if es else "I want to join NewFire"), ("other", "Otro" if es else "Other")]
    con = hero("hero-contact.jpg", "Escríbenos" if es else "Write to us", "Contáctanos" if es else "Contact Us",
               "¿Tienes una pregunta, necesitas oración o quieres un estudio? Aquí estamos." if es else "Have a question, need prayer, or want a study? We are here.")
    note = (("Al tocar «Enviar mensaje», tu mensaje nos llega directo. No se abre ninguna otra aplicación." if es else "When you tap “Send message”, your message comes straight to us. No other app opens.")
            if BREVO_CONTACT[lang] else
            ("Al tocar «Enviar mensaje» se abrirá tu correo con el mensaje listo. También puedes escribirnos directo a info@newfire.mx." if es else "When you tap “Send message” your email app will open with the message ready. You can also write to info@newfire.mx."))
    con += f'''<section><div class="wrap contact-grid">
<div><h2>{"Estamos aquí para ti" if es else "We are here for you"}</h2>
<p>{"Puedes escribirnos con el formulario o directo a nuestro correo." if es else "You can write to us with the form or directly to our email."}</p>
<p class="mail-big"><span aria-hidden="true">✉</span> <a href="mailto:info@newfire.mx">info@newfire.mx</a></p>
<div class="side-quote">{"“Clama a mí, y yo te responderé, y te enseñaré cosas grandes y ocultas que tú no conoces.”" if es else "“Call to me and I will answer you and tell you great and unsearchable things you do not know.”"}<cite>{"Jeremías 33:3" if es else "Jeremiah 33:3"}</cite></div></div>
<form class="form" data-brevo="{BREVO_CONTACT[lang]}" data-lang="{lang}" data-wait="{"Enviando tu mensaje…" if es else "Sending your message…"}" data-ok="{"✅ ¡Gracias! Tu mensaje ya nos llegó. Te responderemos pronto a tu correo. Dios te bendiga." if es else "✅ Thank you! Your message has reached us. We will reply to your email soon. God bless you."}" data-bad="{"Revisa tu correo electrónico: parece que le falta algo (por ejemplo, la @)." if es else "Please check your email address: something seems to be missing (for example, the @)."}" data-err="{"No se pudo enviar. Por favor escríbenos a info@newfire.mx." if es else "It could not be sent. Please write to info@newfire.mx."}">
<h2 class="form-h">{"Envíanos un mensaje" if es else "Send us a message"}</h2>
<div class="f"><label for="fullname">{"Tu nombre" if es else "Your name"}</label><input id="fullname" name="fullname" required autocomplete="name"></div>
<div class="f"><label for="email">{"Tu correo electrónico" if es else "Your email"}</label><input id="email" name="email" type="email" required autocomplete="email"></div>
<div class="f"><label for="phone">{"Tu teléfono" if es else "Your phone"} <small>({"si quieres" if es else "optional"})</small></label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="f"><label for="subject">{"¿Sobre qué nos escribes?" if es else "What is it about?"}</label><select id="subject" name="subject" required>{"".join(f'<option value="{v}">{t}</option>' for v,t in opts)}</select></div>
<div class="f"><label for="message">{"Tu mensaje" if es else "Your message"}</label><textarea id="message" name="message" required></textarea></div>
<input type="text" name="email_address_check" value="" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn btn-flame" type="submit">{"Enviar mensaje" if es else "Send message"}</button>
<p class="note" role="status">{note}</p></form>
</div></section>'''
    write(lang, "contacto/", "en/contact/", 6, "Contacto – NewFire" if es else "Contact – NewFire", "Contáctanos." if es else "Contact us.", con)
