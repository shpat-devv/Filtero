import { Component, input, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

export interface MenuItem {
  title: string;
  link: string;
}

@Component({
  selector: 'app-header',
  imports: [RouterLink],
  templateUrl: './header.html',
  styleUrl: './header.css',
})
export class Header {
  readonly title = input.required<string>();
  readonly subtitle = input.required<string>();
  readonly buttonText = input('Pages');
  readonly menuItems = input<MenuItem[]>([]);

  protected readonly menuVisible = signal(false);

  protected toggleMenu() {
    this.menuVisible.update((visible) => !visible);
  }
}
