from typing import List
from pypdf import PageRange, PdfWriter


class Merger:
    def __init__(self):
        self._merger = PdfWriter()
        self._merged_count = 0

    def merge_pdfs(self, pdf_list: List['PdfPart']):
        self._merged_count = 0
        for pdf in pdf_list:
            try:
                with open(pdf.path, 'rb') as pdf_file:
                    self._merger.append(pdf_file, pages=pdf.pages)
                    self._merged_count += 1

            except Exception as e:
                print(f"Error merging {pdf.path}: {e}")
                continue

        return self

    def save(self, output_path=None):
        if output_path is None:
            output_path = 'merged_output.pdf'

        if not output_path.endswith('.pdf'):
            output_path += '.pdf'

        # save
        try:
            with open(output_path, 'wb') as output_pdf:
                self._merger.write(output_pdf)
        
            self._merger.close()
            self._merger = PdfWriter()

        except Exception as e:
            self._merged_count = 0
            print(f"Error saving merged PDF: {e}")

        return self._merged_count


class PdfPart:
    def __init__(self, path, pages_slice: str):
        self.path = path
        self.filename = path.split("/")[-1]
        self.pages = PageRange(pages_slice)
    

if __name__ == "__main__":
    pdf1 = PdfPart("../pdf1.pdf", ":")
    pdf2 = PdfPart("../pdf2.pdf", ":")
    
    merger_instance = Merger()
    merger_instance.merge_pdfs([pdf1, pdf2]).save("../merged_example.pdf")





