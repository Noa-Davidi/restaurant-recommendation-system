import { environment } from '../../environments/environment';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule, DatePipe } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { UserService } from '../../services/user.service';
import { Router } from '@angular/router'; // Import the Router
import { CartService } from '../../services/cart.service';

@Component({
  selector: 'app-enter',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './enter.component.html',
  styleUrls: ['./enter.component.css'],
  providers: [DatePipe] // Add DatePipe to providers
  
})
export class EnterComponent {
  email = '';
  password = '';
  birthDate = '';
  gender = '';
  ethnicity = '';
  country = '';
  occupation = '';
  showError = false; // Flag to control the visibility of the error message

  constructor(
    private http: HttpClient,
    public userService: UserService, 
    private router: Router, 
    private datePipe: DatePipe,
    private cartService: CartService
  ) 
  {
    // public name: שם הסרביס
  }

//   login() {
//     const loginData = {
//       password: this.password,
//       mail: this.email

//     };

//     this.http.post('http://localhost:5000/login', loginData)
//       .subscribe(
//         (response) => {
//           // שמור את המייל גם בסרביס וגם ב-localStorage
//           this.userService.setUserMail(this.email);
//           localStorage.setItem('userMail', this.email);

//           console.log('Login successful', response);
//           this.router.navigate(['/recommendations']);
//         },
//         (error) => {
//           console.log('Login failed', error);
//           this.showError = true;
//           setTimeout(() => {
//             this.showError = false;
//           }, 2500); // ההודעה תיעלם אחרי 2.5 שניות
//         }
//     );
//   }

//   register() {
//     // Format the birthDate to 'dd/MM/yyyy'
//     const formattedBirthDate = this.datePipe.transform(this.birthDate, 'dd/MM/yyyy');

//     // הנתונים שמתקבלים
//   const registerData = {
//     id: this.password,
//     born_date: formattedBirthDate, // Use the formatted date
//     gender: this.gender,
//     eda: this.ethnicity,
//     Country_of_origin: this.country,
//     Profession: this.occupation,
//     mail: this.email,
//   };

//   this.http.post('http://localhost:5000/customer', registerData)
//     .subscribe(
//       (response) => {
//         // שמור את המייל גם בסרביס וגם ב-localStorage
//         this.userService.setUserMail(this.email);
//         localStorage.setItem('userMail', this.email);

//         console.log('Registration successful', response);
//         this.router.navigate(['/recommendations']);

//         //נשמור את כל פרטי המשתמש בסרוויס
//         //מעבר לדף הבא
//         //בדף הבא בטעינה נביא את כל ההמלצות

//         // Handle successful registration (e.g., redirect to another page)
//       },
//       (error) => {
//         console.log('Registration failed', error);
//               if (error.status === 409) {
//         alert('מייל זה כבר רשום במערכת');
//       } else {
//         alert('שגיאה בהרשמה');
//       }

//         // Handle registration error (e.g., display an error message)
//       }
//     );
// }

login() {
  // ודא שהמייל תמיד נשלח ומאוחסן באותיות קטנות וללא רווחים
  const cleanEmail = this.email.trim().toLowerCase();

  const loginData = {
    password: this.password,
    mail: cleanEmail
  };

  this.http.post(`${environment.apiUrl}/login`, loginData)
    .subscribe(
      (response) => {
        
        // נקה את העגלה הקודמת
this.cartService.clearCart();
localStorage.removeItem('orderDishes');

// שמור את המייל של המשתמש החדש
this.userService.setUserMail(cleanEmail);
localStorage.setItem('userMail', cleanEmail);

        console.log('Login successful', response);
        this.router.navigate(['/recommendations']);
      },
      (error) => {
        console.log('Login failed', error);
        this.showError = true;
        setTimeout(() => {
          this.showError = false;
        }, 2500); // ההודעה תיעלם אחרי 2.5 שניות
      }
  );
}

register() {
  // ודא שהמייל תמיד נשלח ומאוחסן באותיות קטנות וללא רווחים
  const cleanEmail = this.email.trim().toLowerCase();
  const formattedBirthDate = this.datePipe.transform(this.birthDate, 'dd/MM/yyyy');

  const registerData = {
    id: this.password,
    born_date: formattedBirthDate,
    gender: this.gender,
    eda: this.ethnicity,
    Country_of_origin: this.country,
    Profession: this.occupation,
    mail: cleanEmail,
  };

  this.http.post(`${environment.apiUrl}/customer`, registerData)
    .subscribe(
      (response) => {
        // נקה את העגלה הקודמת
        this.cartService.clearCart();
        localStorage.removeItem('orderDishes');

        // שמור את המייל של המשתמש החדש
        this.userService.setUserMail(cleanEmail);
        localStorage.setItem('userMail', cleanEmail);

        console.log('Registration successful', response);
        this.router.navigate(['/recommendations']);
      },
      (error) => {
        console.log('Registration failed', error);
        if (error.status === 409) {
          alert('מייל זה כבר רשום במערכת');
        } else {
          alert('שגיאה בהרשמה');
        }
      }
    );
}

  enterToRecom(){
    console.log('Going to recommendations...');

    this.router.navigate(['/recommendations']);


  }
}

