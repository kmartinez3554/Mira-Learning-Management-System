from base64 import b64encode
from io import BytesIO
from threading import Lock

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


# Django can handle several requests at once. Matplotlib recommends serializing
# rendering when using threads, so each chart gets exclusive access here.
_render_lock = Lock()


def render_grade_distribution(distribution):
    """Render calculated grade-band counts as an embeddable PNG image.

    The statistics services calculate the data. This function only draws it.

    References:
    https://matplotlib.org/stable/gallery/user_interfaces/web_application_server_sgskip.html
    https://matplotlib.org/stable/gallery/lines_bars_and_markers/barh.html
    https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar_label.html
    https://matplotlib.org/stable/users/faq.html#work-with-threads
    """
    if not distribution['student_count']:
        return None

    labels = [band['label'] for band in distribution['bands']]
    counts = [band['count'] for band in distribution['bands']]

    with _render_lock:
        # Figure and the Agg canvas draw directly to an image
        figure = Figure(figsize=(7, 3.5), dpi=120, layout='constrained')
        FigureCanvasAgg(figure)
        axes = figure.subplots()

        # Each grade band gets a horizontal bar whose length is its student count.
        bars = axes.barh(labels, counts)
        axes.invert_yaxis()

        # Set labels for student counts.
        # Extra space on the right keeps the labels inside the image.
        axes.set_xlabel('Students')
        axes.xaxis.set_major_locator(MaxNLocator(integer=True, min_n_ticks=1))
        axes.set_xlim(0, max(counts) * 1.2)
        axes.bar_label(bars, fmt='%d', padding=3)

        # Keep the PNG in memory. Base64 converts its bytes into text that can
        # be included in the template's img src attribute.
        with BytesIO() as image_buffer:
            figure.savefig(image_buffer, format='png')
            encoded_image = b64encode(image_buffer.getvalue()).decode('ascii')

    return f'data:image/png;base64,{encoded_image}'
