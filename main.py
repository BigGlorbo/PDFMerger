from merger_tools import Merger, PdfPart
from typing import List
from io import BytesIO
import base64
import customtkinter as ctk
import tkinter.messagebox as mbox
from PIL import Image
from datetime import datetime


ICON_TRASH_B64 = """
iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAACXBIWXMAAAsTAAALEwEAmpwYAAAAS0lEQVR4nGNgGCmggYGB4T8a7iDXsP8U4oG3YHiA/7QOnv/0tAAGcBk2agEcjFqAAkYtGAEWPCajHHpEigWeUA3/STDcgxQLhg4AANBpyF91Yz5wAAAAAElFTkSuQmCC
"""
ICON_TRASH_PIL = Image.open(BytesIO(base64.b64decode(ICON_TRASH_B64)))
ICON_TRASH = ctk.CTkImage(light_image=ICON_TRASH_PIL, dark_image=ICON_TRASH_PIL, size=(16,16))

class Model:
    def __init__(self):
        super().__init__()
        self.pdf_list = []
        self.merger = Merger()


    def add_pdf(self, pdf_filename):
        pdf = PdfPart(pdf_filename, ":")
        self.pdf_list.append(pdf)


    def remove_pdf(self, pdf_object: PdfPart):
        try:
            self.pdf_list.remove(pdf_object)
            # self.trigger_event("pdf_removed", {'name': pdf_object.id})
        except ValueError:
            # self.trigger_event("pdf_removed", {'name': "None"})
            pass

    def clear_pdf_list(self):
        self.pdf_list.clear()
        # self.trigger_event("pdf_list_cleared")


    def merge_pdfs(self, filepath: str=None):
        if len(self.pdf_list) == 0:
            # self.trigger_event("pdf_merged", {'count': 0})
            pass

        if filepath is None:
            filepath = f"./merged_output_{datetime.now().strftime('%y%m%d_%H%M%S')}.pdf"

        count = self.merger.merge_pdfs(self.pdf_list).save(filepath)
        return count
        #self.trigger_event("pdf_merged", {'count': count})



class PDFDisplayFrame(ctk.CTkScrollableFrame):
    def __init__(self, master, title, values: List["PdfPart"] = []):
        super().__init__(master, label_text=title)
        self.grid_columnconfigure(0, weight=1)
        self.pdf_values = values
        self.widgets = []

    def update_values(self, pdf_values):
        for entry in getattr(self, "widgets", []):
            entry.destroy()

        self.widgets = []

        for i, pdf in enumerate(pdf_values):
            pdf_entry = PDFOption(self, pdf, i)
            pdf_entry.grid(row=i, column=0, padx=(10, 5), pady=(0, 0), sticky="ew")
            self.widgets.append(pdf_entry)

    def bind_widgets(self, callback):
        for widget in self.widgets:
            widget.remove_button.configure(command=lambda w=widget: callback(w.pdf_part))



class PDFOption(ctk.CTkFrame):
    def __init__(self, master, pdf_part: PdfPart, idx=0):
        super().__init__(master)
        self.pdf_part = pdf_part

        self.grid_columnconfigure(0, minsize=32) 
        self.grid_columnconfigure(1, minsize=40)  
        self.grid_columnconfigure(2, weight=1)    

        # idx
        self.idx_label = ctk.CTkLabel(self, text=f"{idx+1:02d}", width=32, anchor="w", font=ctk.CTkFont(size=24))
        self.idx_label.grid(row=0, column=0, padx=(0, 0), pady=5, sticky="w")

        # remove button
        self.remove_button = ctk.CTkButton(
            self, image=ICON_TRASH, text="",
            width=32, height=32,
            fg_color="#b81a1a", hover_color="#4f0b0b")
        self.remove_button.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.labelframe = ctk.CTkScrollableFrame(self, orientation="horizontal", height=30)
        self.labelframe.grid(row=0, column=2, padx=(5, 0), pady=5, sticky="nsew")
        self.labelframe.grid_columnconfigure(0, weight=1)

        # label
        self.label = ctk.CTkLabel(self.labelframe, text=pdf_part.filename, font=ctk.CTkFont(size=16, weight="bold"))
        self.label.grid(row=0, column=2, padx=(5, 5), pady=5, sticky="nsew")

        # filepath
        self.label2 = ctk.CTkLabel(self.labelframe, text=pdf_part.path, font=ctk.CTkFont(size=12), text_color="#888888")
        self.label2.grid(row=0, column=3, padx=(5, 10), pady=5, sticky="e")



class View(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF Merger")
        self.geometry("600x450")

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.scrollable_checkbox_frame = PDFDisplayFrame(self, title="Selected PDFs")
        self.scrollable_checkbox_frame.grid(row=0, column=0, padx=10, pady=(0, 0), sticky="nsew")

        self.button_frame = ctk.CTkFrame(self)
        self.button_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.button_frame.grid_columnconfigure(0, weight=1)
        self.button_frame.grid_columnconfigure(1, weight=1)
        self.button_frame.grid_columnconfigure(2, weight=1)

        self.add_button = ctk.CTkButton(self.button_frame, text="Add PDFs", fg_color="green", hover_color="darkgreen")
        self.add_button.grid(row=0, column=0, padx=(0,10), sticky="nsew")

        self.clear_button = ctk.CTkButton(self.button_frame, text="Clear List", fg_color="red", hover_color="darkred")
        self.clear_button.grid(row=0, column=1, padx=(0,5), sticky="nsew")

        self.merge_button = ctk.CTkButton(self.button_frame, text="Merge PDFs")
        self.merge_button.grid(row=0, column=2,padx=(5,0), sticky="nsew")

    def update_pdf_list(self, pdf_list):
        self.scrollable_checkbox_frame.update_values(pdf_list)



class Controller:
    def __init__(self):
        self.model = Model()
        self.view = View()
        self.update_view()
        self._bind()


    def _bind(self):
        self.view.add_button.configure(command=self.add_pdfs)
        self.view.merge_button.configure(command=self.merge_pdfs)
        self.view.clear_button.configure(command=self.clear_pdf_list)


    def add_pdfs(self):
        filename = ctk.filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if filename:
            print(f"Adding {filename}")
            self.model.add_pdf(filename)
            self.update_view()


    def remove_pdf(self, pdf_part: PdfPart):
        print(f"Removing {pdf_part.filename}.")
        self.model.remove_pdf(pdf_part)
        self.update_view()


    def clear_pdf_list(self):
        print("Clearing PDF list.")
        self.model.clear_pdf_list()
        self.update_view()


    def merge_pdfs(self):
        print([p.filename for p in self.model.pdf_list])
        if not self.model.pdf_list:
            print("No PDFs selected for merging.")
            return False

        filepath = ctk.filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=f"./merged_{datetime.now().strftime('%y%m%d_%H%M%S')}.pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Save merged PDF as..."
        )

        if not filepath:
            print("Save cancelled.")
            return False

        succ_c = self.model.merge_pdfs(filepath)
        print(f"Merged {succ_c}.")
        if succ_c:
            mbox.showinfo("Success", f"Merged {succ_c} PDFs saved at:\n{filepath}")
        else:
            mbox.showerror("Error", "Failed.")


    def update_view(self):
        self.view.update_pdf_list(self.model.pdf_list)
        self.view.scrollable_checkbox_frame.bind_widgets(self.remove_pdf)

    def start_gui(self):
        self.view.mainloop()


def main_ui():
    app = Controller()
    app.start_gui()

if __name__ == "__main__":
    main_ui()