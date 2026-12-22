import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { Header } from './header';

describe('Header', () => {
  it('opens and closes the menu', async () => {
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
    const fixture = TestBed.createComponent(Header);
    fixture.componentRef.setInput('title', 'Filtero');
    fixture.componentRef.setInput('subtitle', 'Test');
    fixture.componentRef.setInput('menuItems', [{ title: 'About', link: '/about' }]);
    await fixture.whenStable();

    const page = fixture.nativeElement as HTMLElement;
    const button = page.querySelector('button')!;
    const menu = page.querySelector('nav')!;
    expect(menu.classList).not.toContain('visible');
    expect(page.querySelector('a')?.getAttribute('href')).toBe('/about');

    button.click();
    await fixture.whenStable();
    expect(menu.classList).toContain('visible');

    button.click();
    await fixture.whenStable();
    expect(menu.classList).not.toContain('visible');
  });
});
