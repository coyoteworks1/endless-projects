<?xml version="1.0" encoding="utf-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" version="1.0" encoding="UTF-8" indent="yes"/>
  <xsl:template match="/">
    <html lang="en">
      <head>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title><xsl:value-of select="/rss/channel/title"/> — RSS Feed</title>
        <style>
          body { margin: 0; background: #f7f6f2; color: #111111; font: 16px/1.6 system-ui, sans-serif; }
          main { max-width: 780px; margin: 2rem auto; padding: 0 1.25rem; }
          .banner { border-bottom: 1px solid #d8d5cc; padding-bottom: 1rem; margin-bottom: 1.5rem; }
          .item { background: #ffffff; border: 1px solid #d8d5cc; padding: 1rem 1.25rem; margin-bottom: 1rem; }
          .item h2 { margin: 0 0 0.35rem; font-size: 1.1rem; }
          .meta { color: #525252; font-size: 0.85rem; margin-bottom: 0.5rem; }
          a { color: #111111; }
        </style>
      </head>
      <body>
        <main>
          <div class="banner">
            <h1><xsl:value-of select="/rss/channel/title"/></h1>
            <p><xsl:value-of select="/rss/channel/description"/></p>
          </div>
          <xsl:for-each select="/rss/channel/item">
            <article class="item">
              <h2><a href="{link}"><xsl:value-of select="title"/></a></h2>
              <div class="meta"><xsl:value-of select="pubDate"/></div>
              <div><xsl:value-of select="description" disable-output-escaping="yes"/></div>
            </article>
          </xsl:for-each>
        </main>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>
