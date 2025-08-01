import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpClientModule } from '@angular/common/http';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, HttpClientModule],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {
  selectedFile: File | null = null;
  imagePreview: string | ArrayBuffer | null = null;
  predictionResult: any = null;
  errorMessage = '';
  loading = false;
  history: { image: string | ArrayBuffer | null, result: any }[] = [];

  constructor(private http: HttpClient) {}

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];
      const reader = new FileReader();
      reader.onload = () => {
        this.imagePreview = reader.result;
      };
      reader.readAsDataURL(this.selectedFile);
    }
  }

  predict() {
    if (!this.selectedFile) return;

    const formData = new FormData();
    formData.append('file', this.selectedFile);

    this.loading = true;
    this.errorMessage = '';
    this.http.post<any>('http://localhost:5000/predict', formData).subscribe({
      next: (res) => {
        this.predictionResult = res;
        this.history.unshift({ image: this.imagePreview, result: res });
        this.loading = false;
      },
      error: () => {
        this.errorMessage = 'Error al procesar la imagen.';
        this.loading = false;
      }
    });
  }
}
