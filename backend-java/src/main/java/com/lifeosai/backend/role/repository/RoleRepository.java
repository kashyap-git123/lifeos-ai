package com.lifeosai.backend.role.repository;
import com.lifeosai.backend.role.entity.Role;import org.springframework.data.jpa.repository.JpaRepository;import java.util.Optional;
public interface RoleRepository extends JpaRepository<Role,Long>{Optional<Role> findByName(String name);}
