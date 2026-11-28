function redirectUser(event)
    {
      event.preventDefault();
      const role=document.getElementById("role").value;

      if (role === "Employee")
        {
        window.location.href="/employee/";
        }
      else if (role === "Employer")
        {
        window.location.href="/employer/";
        }
    }