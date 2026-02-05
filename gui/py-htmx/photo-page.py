from __future__ import annotations
from typing import Any, Optional, Dict
from pyhtmx import Div, Img
from pyhtmx_gui.kit import Widget, SessionItem, Page

class PhotoWidget(Widget):
    _parameters = ("title", "text", "img_url")

    def __init__(self, session_data: Optional[Dict[str, Any]] = None):
        super().__init__(name="photo-widget", session_data=session_data or {})

        self.base_photo_classes = (
            "max-w-[75vw] max-h-[60vh] w-auto h-auto rounded-3xl shadow-2xl "
            "border-8 border-white object-contain transition-all duration-1000"
        )

        self._title = Div(
            inner_content=self._session_data.get("title", ""),
            _id="photo-title",
            _class="text-[3vw] text-white/60 mb-8 uppercase tracking-widest transition-all duration-700",
        )
        
        self._text = Div(
            inner_content=self._session_data.get("text", ""),
            _id="photo-text",
            _class="text-[10vw] font-bold text-white transition-all duration-500",
        )

        # ❗ Alleen hier aangepast: geen opacity-0 meer bij init
        self._photo = Img(
            src="",
            _id="photo-result",
            _class=f"{self.base_photo_classes} opacity-100 scale-100",
            style={"display": "block"}
        )

        self._widget = Div(
            [self._title, self._text, self._photo],
            _id="photo-container",
            _class="flex flex-col items-center justify-center p-12 bg-black/30 rounded-[3rem] backdrop-blur-xl",
            style={"width": "85vw", "height": "80vh"}
        )

        # Interacties koppelen
        self.add_interaction(
            "title",
            SessionItem(parameter="title", attribute="inner_content", component=self._title)
        )

        self.add_interaction(
            "text",
            SessionItem(parameter="text", attribute="inner_content", component=self._text)
        )
        
        # src blijft ongewijzigd
        self.add_interaction(
            "img_url",
            SessionItem(parameter="img_url", attribute="src", component=self._photo)
        )
        
        # animatie blijft ook ongewijzigd
        self.add_interaction(
            "img_animate",
            SessionItem(
                parameter="img_url",
                attribute="_class",
                component=self._photo,
                transform=lambda x: (
                    f"{self.base_photo_classes} opacity-100 scale-100"
                    if (x and len(x) > 1)
                    else f"{self.base_photo_classes} opacity-0 scale-95"
                ),
            )
        )

class PhotoPage(Page):
    def __init__(self, session_data: Optional[Dict[str, Any]] = None):
        super().__init__(name="photo-page", session_data=session_data or {})
        photo_widget = PhotoWidget(session_data=session_data)
        self.add_component(photo_widget)
        self._page = Div(
            photo_widget.widget,
            _id="photo-page-root",
            _class="h-screen w-screen flex items-center justify-center",
            style={"background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"}
        )
