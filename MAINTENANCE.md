# Midnight Coding

La presentación, las áreas de trabajo y los enlaces del perfil viven en README.md. El taller nocturno es una ilustración estática en assets/banners/midnight.svg. Las dos versiones de las estadísticas y el calendario se generan diariamente en GitHub Actions con scripts/profile.py a partir de actividad pública. El perfil conserva la navegación nativa de GitHub hacia el historial completo.

El reto se administra en data/challenge.json. El portafolio lee esa fuente durante la compilación. La presentación del perfil enlaza al calendario y sigue siendo válida cuando se publica otro proyecto.

Valida el generador con `python3 -m unittest discover -s scripts`. Actualiza la instantánea con `python3 scripts/profile.py`. El flujo usa el token temporal de GitHub Actions. Conserva los créditos y verifica el permiso de redistribución del artista antes de incluir un GIF elegido en el README.
