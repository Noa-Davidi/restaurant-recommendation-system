import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { EnterComponent } from "../component/enter/enter.component";

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  title = 'recommenderSystemByNoaD';
}
