from markdown_it import MarkdownIt

md = MarkdownIt().enable("table")

def render_markdown(content):
    return md.render(content)
