import {
  createContext,
  useContext,
  type AnchorHTMLAttributes,
  type MouseEvent,
  type ReactNode,
} from "react";

interface NavigationContextValue {
  navigate: (to: string) => void;
  pathname: string;
}

const NavigationContext = createContext<NavigationContextValue>({
  navigate: () => undefined,
  pathname: "/",
});

interface NavigationProviderProps extends NavigationContextValue {
  children: ReactNode;
}

export function NavigationProvider({
  children,
  navigate,
  pathname,
}: NavigationProviderProps) {
  return (
    <NavigationContext.Provider value={{ navigate, pathname }}>
      {children}
    </NavigationContext.Provider>
  );
}

interface NavLinkProps
  extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, "className"> {
  children: ReactNode;
  className?: string | ((state: { isActive: boolean }) => string);
  end?: boolean;
  to: string;
}

export function NavLink({
  children,
  className,
  end = false,
  onClick,
  to,
  ...props
}: NavLinkProps) {
  const { navigate, pathname } = useContext(NavigationContext);
  const isActive = end ? pathname === to : pathname.startsWith(to);
  const resolvedClassName =
    typeof className === "function" ? className({ isActive }) : className;

  function handleClick(event: MouseEvent<HTMLAnchorElement>) {
    onClick?.(event);
    if (
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    ) {
      return;
    }
    event.preventDefault();
    navigate(to);
  }

  return (
    <a
      {...props}
      href={to}
      className={resolvedClassName}
      onClick={handleClick}
      aria-current={isActive ? "page" : undefined}
    >
      {children}
    </a>
  );
}

