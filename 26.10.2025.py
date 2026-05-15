# main.py
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.storage.jsonstore import JsonStore
from kivy.properties import StringProperty
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
import os

KV = """
#:kivy 2.1.0

<NoteButton@Button>:
    index: 0

<NoteItem>:
    orientation: 'vertical'
    padding: 10
    spacing: 8

    BoxLayout:
        size_hint_y: None
        height: '40dp'
        spacing: 8

        Label:
            id: title
            text: root.title
            bold: True
            size_hint_x: .8
            text_size: (self.width, None)
            halign: 'left'
            valign: 'middle'

        Label:
            text: root.short
            size_hint_x: .2
            halign: 'right'
            valign: 'middle'

    Label:
        id: preview
        text: root.preview
        size_hint_y: None
        height: self.texture_size[1]
        text_size: (self.width, None)
        halign: 'left'
        valign: 'top'


ScreenManager:
    id: sm

    HomeScreen:
        name: 'home'

    AddScreen:
        name: 'add'

    DetailScreen:
        name: 'detail'

    SettingsScreen:
        name: 'settings'


<HomeScreen>:
    BoxLayout:
        orientation: 'vertical'

        BoxLayout:
            size_hint_y: None
            height: '56dp'
            padding: 8
            spacing: 8

            Label:
                text: "MyNotes"
                bold: True
                font_size: '20sp'
                halign: 'left'
                valign: 'middle'

            Button:
                text: "Настройки"
                size_hint_x: None
                width: '110dp'
                on_release:
                    root.manager.transition = SlideTransition(direction='left')
                    root.manager.current = 'settings'

        ScrollView:
            do_scroll_x: False
            do_scroll_y: True

            GridLayout:
                id: notes_box
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                padding: 8
                spacing: 8

        BoxLayout:
            size_hint_y: None
            height: '56dp'
            spacing: 8
            padding: 8

            Button:
                text: "Добавить заметку"
                on_release:
                    root.manager.transition = SlideTransition(direction='left')
                    root.manager.current = 'add'

            Button:
                text: "Обновить"
                on_release: root.load_notes()

<AddScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 8
        spacing: 8

        BoxLayout:
            size_hint_y: None
            height: '56dp'
            spacing: 8

            Button:
                text: "Назад"
                on_release:
                    root.manager.transition = SlideTransition(direction='right')
                    root.manager.current = 'home'

            Label:
                text: "Новая заметка"
                bold: True
                halign: 'center'
                valign: 'middle'

            Button:
                text: "Сохранить"
                size_hint_x: None
                width: '110dp'
                on_release: root.save_note()

        TextInput:
            id: title_input
            hint_text: "Заголовок"
            size_hint_y: None
            height: '40dp'
            multiline: False

        TextInput:
            id: content_input
            hint_text: "Текст заметки..."
            size_hint_y: 1
            multiline: True

<DetailScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 8
        spacing: 8

        BoxLayout:
            size_hint_y: None
            height: '56dp'

            Button:
                text: "Назад"
                on_release:
                    root.manager.transition = SlideTransition(direction='right')
                    root.manager.current = 'home'

            Label:
                text: root.note_title
                bold: True
                halign: 'center'
                valign: 'middle'

            Button:
                text: "Удалить"
                size_hint_x: None
                width: '90dp'
                on_release: root.delete_current()

        ScrollView:
            Label:
                id: content_label
                text: root.note_content
                size_hint_y: None
                height: self.texture_size[1]
                text_size: (self.width, None)
                halign: 'left'
                valign: 'top'
                padding: (8,8)

<SettingsScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 8
        spacing: 8

        BoxLayout:
            size_hint_y: None
            height: '56dp'

            Button:
                text: "Назад"
                on_release:
                    root.manager.transition = SlideTransition(direction='right')
                    root.manager.current = 'home'

            Label:
                text: "Настройки"
                bold: True
                halign: 'center'
                valign: 'middle'

            Widget:
                size_hint_x: None
                width: '90dp'

        BoxLayout:
            orientation: 'vertical'
            spacing: 10
            padding: 8

            Label:
                text: "Тема приложения"

            BoxLayout:
                size_hint_y: None
                height: '40dp'
                spacing: 8

                Button:
                    text: "Светлая"
                    on_release: root.set_theme('light')

                Button:
                    text: "Темная"
                    on_release: root.set_theme('dark')
"""

class HomeScreen(Screen):
    def on_enter(self):
        # Ждем чуть-чуть, чтобы ids гарантированно были доступны
        Clock.schedule_once(lambda dt: self.load_notes(), 0.05)

    def load_notes(self):
        app = App.get_running_app()
        notes = app.load_all_notes()
        notes_box = self.ids.get('notes_box')
        if not notes_box:
            return  # безопасный выход, если id еще не доступен

        notes_box.clear_widgets()

        if not notes:
            lbl = Button(
                text='Нет заметок. Добавьте первую!',
                size_hint_y=None,
                height='50dp',
                disabled=True
            )
            notes_box.add_widget(lbl)
            return

        for note in notes:
            title = note['title']
            content = note['content']
            preview = content[:200] + ('...' if len(content) > 200 else '')

            # создаём кнопку и корректно захватываем id заметки в замыкании
            btn = Button(
                text=f"{title}\n{preview}",
                halign='left',
                valign='middle',
                size_hint_y=None,
                height='80dp'
            )
            note_id = note['id']  # сохранение в локальную переменную для замыкания

            def on_release_handler(instance, nid=note_id):
                self.open_note(nid)

            btn.bind(on_release=on_release_handler)
            notes_box.add_widget(btn)

    def open_note(self, note_id):
        app = App.get_running_app()
        if not app.store.exists(note_id):
            return
        note = app.store.get(note_id)
        detail = self.manager.get_screen('detail')
        detail.note_id = note_id
        detail.note_title = note.get('title', '')
        detail.note_content = note.get('content', '')
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'detail'


class AddScreen(Screen):
    def save_note(self):
        title = self.ids.title_input.text.strip()
        content = self.ids.content_input.text.strip()
        if not title and not content:
            # ничего не сохраняем
            return
        app = App.get_running_app()
        app.add_note(title if title else 'Без названия', content)
        # очистить поля
        self.ids.title_input.text = ''
        self.ids.content_input.text = ''
        # вернуться на главный экран и обновить список
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'home'


class DetailScreen(Screen):
    note_id = StringProperty('')
    note_title = StringProperty('')
    note_content = StringProperty('')

    def on_pre_enter(self):
        # обновим содержимое перед отображением
        self.ids.content_label.text = self.note_content

    def delete_current(self):
        if not self.note_id:
            return
        app = App.get_running_app()
        app.delete_note(self.note_id)
        # вернуться на главный
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'home'


class SettingsScreen(Screen):
    def set_theme(self, mode):
        app = App.get_running_app()
        app.set_theme(mode)


class NoteItem(BoxLayout):
    title = StringProperty('')
    preview = StringProperty('')
    short = StringProperty('')


class NotesApp(App):
    store: JsonStore
    theme = StringProperty('light')

    def build(self):
        # размер окна для десктопа (можно удалить для авто)
        Window.size = (420, 700)
        self.title = "MyNotes - Kivy Example"
        # хранилище рядом со скриптом
        path = os.path.join(os.path.dirname(__file__), 'mynotes_store.json')
        self.store = JsonStore(path)
        # загрузить тему, если сохранена
        if self.store.exists('meta') and 'theme' in self.store.get('meta'):
            self.theme = self.store.get('meta')['theme']
            self.apply_theme()
        # Builder.load_string должен вызываться в конце, после определения классов
        return Builder.load_string(KV)

    def apply_theme(self):
        if self.theme == 'dark':
            Window.clearcolor = (0.12, 0.12, 0.12, 1)
        else:
            Window.clearcolor = (1, 1, 1, 1)

    # Helpers для хранения заметок
    def _next_id(self):
        if not self.store.exists('meta'):
            self.store.put('meta', counter=2, theme=self.theme)
            return 'note_1'
        meta = self.store.get('meta')
        counter = meta.get('counter', 1)
        nid = f'note_{counter}'
        # увеличим счётчик
        self.store.put('meta', counter=counter + 1, theme=meta.get('theme', self.theme))
        return nid

    def add_note(self, title, content):
        nid = self._next_id()
        self.store.put(nid, title=title, content=content)
        # ensure meta exists
        if not self.store.exists('meta'):
            self.store.put('meta', counter=2, theme=self.theme)

    def load_all_notes(self):
        notes = []
        for key in self.store.keys():
            if key.startswith('note_'):
                data = self.store.get(key)
                notes.append({'id': key, 'title': data.get('title', ''), 'content': data.get('content', '')})
        # сортируем по номеру (по убыванию — последние сверху)
        notes_sorted = sorted(notes, key=lambda x: int(x['id'].split('_')[1]), reverse=True)
        return notes_sorted

    def delete_note(self, note_id):
        if self.store.exists(note_id):
            self.store.delete(note_id)

    def set_theme(self, mode):
        if mode not in ('light', 'dark'):
            return
        self.theme = mode
        # сохранить тему в meta
        if self.store.exists('meta'):
            meta = self.store.get('meta')
            self.store.put('meta', counter=meta.get('counter', 1), theme=self.theme)
        else:
            self.store.put('meta', counter=1, theme=self.theme)
        self.apply_theme()


if __name__ == '__main__':
    NotesApp().run()
