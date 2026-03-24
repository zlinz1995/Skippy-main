from .ui_markup import BODY_HTML
from .ui_script import SCRIPT
from .ui_styles import STYLE


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Recovery Assistant</title>
  <style>
{style}
  </style>
</head>
<body>
{body}
  <script>
{script}
  </script>
</body>
</html>
""".format(style=STYLE, body=BODY_HTML, script=SCRIPT)
