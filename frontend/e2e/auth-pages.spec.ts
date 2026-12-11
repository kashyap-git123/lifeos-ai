import {test,expect} from "@playwright/test";
test("login page exposes accessible credentials form",async({page})=>{
 await page.goto("/login");
 await expect(page.getByRole("heading",{name:"Sign in to your workspace"})).toBeVisible();
 await expect(page.getByLabel("Email address")).toHaveAttribute("type","email");
 await expect(page.getByLabel("Password")).toHaveAttribute("type","password");
 await expect(page.getByRole("button",{name:/sign in/i})).toBeVisible();
});
test("register page is reachable from login",async({page})=>{
 await page.goto("/login");
 await page.getByRole("link",{name:/create an account/i}).click();
 await expect(page).toHaveURL(/register/);
 await expect(page.getByRole("heading")).toBeVisible();
});
