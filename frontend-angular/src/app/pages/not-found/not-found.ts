import { Component } from '@angular/core';

@Component({
  selector: 'app-not-found',
  template: `
    <div class="not-found">
      <h1>404 - Not Found</h1>
    </div>
  `,
  styles: `
    .not-found {
      font-family: 'Slime Drip';
      font-size: 3rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      text-align: center;
    }
  `,
})
export class NotFound {}
